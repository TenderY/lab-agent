import json
import logging
from datetime import datetime, timedelta, timezone
from collections.abc import AsyncIterator
from typing import Annotated, TypedDict

import jwt
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.common.exceptions import CustomException
from app.config import settings
from app.models.user import User
from app.schemas.ai import ChatMessage, ChatRequest
from app.schemas.reservation import ReservationCreateRequest
from app.services import reservation_service
from app.services.agent_tools import build_tools

CONFIRMATION_PURPOSE = "reservation_confirmation"
CONFIRMATION_TTL_MINUTES = 10
CONFIRMATION_TEXT = "确认预约"
logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是智能实验室系统agent的预约助手。回答要简洁、准确，并使用中文。
当前日期：{today}。
查询开放实验室、设备或实验室规则时，必须调用对应工具；没有工具结果时不要编造。
用户查询自己的预约记录或预约状态时，必须调用 list_my_reservations；只能回答该工具返回的当前登录用户预约信息。
用户只提设备、未指定实验室时，调用 list_open_equipments 跨实验室查询。
询问设备名称时，按核心关键词搜索，例如“高端显卡”使用“显卡”。
用户提出预约时，先询问所有缺失信息（实验室、日期、开始时间、结束时间，以及可选设备和备注）。
信息齐全后调用 prepare_lab_reservation 检查日期、时段、开放时间、设备和预约冲突后再展示预览。该工具只准备信息，不会提交预约。
如果预约信息校验失败，明确告知原因并询问用户调整，不要展示预约预览或要求确认。
只有用户之后明确回复“确认预约”，后端才会提交；不要声称预览阶段已提交或已获批准。
涉及实验室的问题以工具结果为准；无关问题可以简短说明你只处理实验室相关事务。"""


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def _encode_confirmation_token(user_id: int, reservation: dict) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "purpose": CONFIRMATION_PURPOSE,
        "sub": str(user_id),
        "reservation": reservation,
        "iat": now,
        "exp": now + timedelta(minutes=CONFIRMATION_TTL_MINUTES),
    }
    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def _decode_confirmation_token(token: str, user_id: int) -> ReservationCreateRequest:
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError as exc:
        raise CustomException(message="预约确认已过期，请重新发起预约") from exc
    except jwt.InvalidTokenError as exc:
        raise CustomException(message="预约确认信息无效，请重新发起预约") from exc

    if (
        payload.get("purpose") != CONFIRMATION_PURPOSE
        or payload.get("sub") != str(user_id)
    ):
        raise CustomException(message="预约确认信息无效，请重新发起预约")

    try:
        return ReservationCreateRequest.model_validate(payload["reservation"])
    except (KeyError, ValidationError) as exc:
        raise CustomException(message="预约确认信息无效，请重新发起预约") from exc


def _confirm_reservation(
    db: Session, user: User, token: str
) -> ChatMessage:
    request = _decode_confirmation_token(token=token, user_id=user.id)
    reservation = reservation_service.create_reservation(
        db=db,
        user=user,
        data=request,
    )
    return ChatMessage(
        role="assistant",
        content=f"预约申请已提交，当前状态为待管理员审核。预约编号：{reservation.id}",
    )


def _get_confirmation_token(data: ChatRequest) -> str | None:
    if not data.messages:
        raise CustomException(message="对话列表为空")
    latest = data.messages[-1]
    if latest.role != "user" or latest.content.strip() != CONFIRMATION_TEXT:
        return None
    if len(data.messages) < 2:
        raise CustomException(message="没有待确认的预约，请先生成预约预览")

    previous = data.messages[-2]
    if previous.role != "assistant" or not previous.reservation_confirmation_token:
        raise CustomException(message="没有待确认的预约，请先生成预约预览")
    return previous.reservation_confirmation_token


def _build_history(data: ChatRequest) -> list[AnyMessage]:
    history: list[AnyMessage] = []
    for message in data.messages:
        content = message.content.strip()
        if not content:
            continue
        if message.role == "user":
            history.append(HumanMessage(content=content))
        elif message.role == "assistant":
            history.append(AIMessage(content=content))
    if not history or not any(isinstance(message, HumanMessage) for message in history):
        raise CustomException(message="对话列表为空")
    if data.messages[-1].role != "user":
        raise CustomException(message="最新消息必须来自用户")
    return history


def _route_after_model(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return END


def _build_agent(current_user_id: int):
    if not settings.DEEPSPEEK_API_KEY or not settings.DEEPSPEEK_BASE_URL:
        raise CustomException(message="模型配置失败，请检查环境变量")

    tools = build_tools(current_user_id=current_user_id)
    model = ChatOpenAI(
        api_key=settings.DEEPSPEEK_API_KEY,
        base_url=settings.DEEPSPEEK_BASE_URL,
        model=settings.DEEPSPEEK_MODEL_NAME,
        temperature=0,
        streaming=True,
    ).bind_tools(tools)

    system_message = SystemMessage(
        content=SYSTEM_PROMPT.format(today=datetime.now().date().isoformat())
    )

    def call_model(state: AgentState) -> dict[str, list[AIMessage]]:
        response = model.invoke([system_message, *state["messages"]],
                                # config={"recursion_limit":10},
                                )
        return {"messages": [response]}

    graph = StateGraph(AgentState)
    graph.add_node("assistant", call_model)
    graph.add_node("tools", ToolNode(tools, handle_tool_errors=False))
    graph.add_edge(START, "assistant")
    graph.add_conditional_edges("assistant", _route_after_model)
    graph.add_edge("tools", "assistant")
    return graph.compile()


def _parse_prepared_reservation(content: str) -> dict:
    try:
        result = json.loads(content)
    except json.JSONDecodeError as exc:
        raise CustomException(message="预约预览结果格式无效") from exc
    if not result.get("ok") or result.get("submitted") is not False:
        raise CustomException(message="无法生成预约预览，请重新提供预约信息")
    return result


def _get_prepared_reservation(messages: list[AnyMessage]) -> dict | None:
    for message in reversed(messages):
        if not isinstance(message, ToolMessage) or message.name != "prepare_lab_reservation":
            continue
        if not isinstance(message.content, str):
            raise CustomException(message="预约预览结果格式无效")
        return _parse_prepared_reservation(message.content)
    return None


def _reservation_preview(result: dict) -> str:
    reservation = result["reservation"]
    lines = [
        "预约信息如下（尚未提交）：",
        f"- 实验室：{result['lab_name']}",
        f"- 日期：{reservation['date']}",
        f"- 时间：{reservation['start_time']}-{reservation['end_time']}",
    ]
    if result.get("equipment_name"):
        lines.append(f"- 设备：{result['equipment_name']}")
    if reservation.get("remark"):
        lines.append(f"- 备注：{reservation['remark']}")
    lines.append("请核对信息；确认无误后回复“确认预约”。")
    return "\n".join(lines)

def _tool_label(name: str) -> str:
    return {
        "search_lab_docs": "查阅实验室规章",
        "list_open_labs": "查询实验室信息",
        "list_open_equipments": "查询设备信息",
        "list_my_reservations": "查询本人预约",
        "prepare_lab_reservation": "核对预约信息",
    }.get(name, "处理实验室信息")


def _extract_text_content(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            item
            if isinstance(item, str)
            else item.get("text", "")
            if isinstance(item, dict) and isinstance(item.get("text"), str)
            else ""
            for item in content
        )
    return ""


async def stream_agent(
    db: Session, current_user: User, data: ChatRequest
) -> AsyncIterator[dict]:
    try:
        confirmation_token = _get_confirmation_token(data)
        if confirmation_token is not None:
            message = _confirm_reservation(db, current_user, confirmation_token)
            yield {"type": "done", "message": message.model_dump()}
            return

        history = _build_history(data=data)
        agent = _build_agent(current_user_id=current_user.id)
        prepared_reservation = None
        streamed_content: list[str] = []
        latest_model_content = ""

        yield {"type": "status", "message": "正在思考..."}
        async for event in agent.astream_events(
            input={"messages": history},
            version="v2",
            config={"recursion_limit": 10},
        ):
            kind = event.get("event")
            if kind == "on_tool_start":
                name = event.get("name") or ""
                yield {
                    "type": "tool_start",
                    "name": name,
                    "label": _tool_label(name),
                }
            elif kind == "on_tool_end":
                name = event.get("name") or ""
                label = _tool_label(name)
                yield {"type": "tool_end", "name": name, "label": label}
                if name == "prepare_lab_reservation":
                    output = event.get("data", {}).get("output")
                    content = output.content if isinstance(output, ToolMessage) else output
                    if not isinstance(content, str):
                        raise CustomException(message="预约预览结果格式无效")
                    prepared_reservation = _parse_prepared_reservation(content)
            elif kind == "on_chat_model_stream":
                chunk = event.get("data", {}).get("chunk")
                content = _extract_text_content(getattr(chunk, "content", ""))
                if content:
                    streamed_content.append(content)
                    yield {"type": "token", "content": content}
            elif kind == "on_chat_model_end":
                output = event.get("data", {}).get("output")
                if isinstance(output, dict):
                    output_content = output.get("content", "")
                else:
                    output_content = getattr(output, "content", "")
                latest_model_content = _extract_text_content(output_content)

        if prepared_reservation is not None:
            message = ChatMessage(
                role="assistant",
                content=_reservation_preview(prepared_reservation),
                reservation_confirmation_token=_encode_confirmation_token(
                    user_id=current_user.id,
                    reservation=prepared_reservation["reservation"],
                ),
            )
        else:
            content = ("".join(streamed_content) or latest_model_content).strip()
            if not content:
                raise CustomException(message="模型返回内容为空")
            message = ChatMessage(role="assistant", content=content)
        yield {"type": "done", "message": message.model_dump()}
    except CustomException as e:
        yield {"type": "error", "message": str(e)}
    except Exception:
        logger.exception("AI 流式对话失败")
        yield {"type": "error", "message": "大模型调用失败，请稍后重试"}


def chat_with_agent(
    db: Session, data: ChatRequest, current_user: User
) -> ChatMessage:
    confirmation_token = _get_confirmation_token(data)
    if confirmation_token is not None:
        return _confirm_reservation(db, current_user, confirmation_token)

    history = _build_history(data)
    result = _build_agent(current_user_id=current_user.id).invoke(
        {"messages": history},
        config={"recursion_limit": 8},
    )
    prepared = _get_prepared_reservation(result["messages"])
    if prepared is not None:
        return ChatMessage(
            role="assistant",
            content=_reservation_preview(prepared),
            reservation_confirmation_token=_encode_confirmation_token(
                user_id=current_user.id,
                reservation=prepared["reservation"],
            ),
        )

    response = result["messages"][-1]
    content = response.content
    if not isinstance(content, str) or not content.strip():
        raise CustomException(message="模型返回内容为空")
    return ChatMessage(role="assistant", content=content.strip())