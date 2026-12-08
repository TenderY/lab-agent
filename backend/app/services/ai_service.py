from app.config import settings
from openai import OpenAI
from app.common.exceptions import CustomException

from app.schemas.ai import ChatRequest,ChatMessage

from app.services import kb_service
from app.services import lab_service
from app.services import equ_service

from sqlalchemy.orm import Session
import json

SYSTEM_PROMPT = """你是智能实验室预约系统的助手，回答要简洁。
如果下面提供了实验室资料，请依据资料回答，不要编造资料里没有的时间、规则、设备等信息。

查询当前有哪些开放实验室、某实验室有哪些设备时，必须调用工具，不要编造。
用户只提设备、没有指定实验室时，调用 list_open_equipments 跨实验室查询，不要逐个查询实验室；提到具体实验室时再传入实验室ID。
询问设备名称时，按核心名称关键词查询，例如“高端显卡”使用“显卡”作为关键词。
你不能替用户提交预约，也不能直接改数据库。
如果用户要预约，请说明去「实验室列表」选择后提交，等待管理员审核。
如果用户问了跟实验室无关的内容，可以直接拒绝回答。
"""

TOOL = [
    {
        "type": "function",
        "function": {
            "name": "list_open_labs",
            "description": "查询当前开放的实验室，可以按名称关键字筛选",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "实验室名称关键字，支持模糊匹配"
                    }
                }
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "list_open_equipments",
            "description": "查询启用设备，可选按设备名称关键字和实验室ID筛选。不指定实验室ID时跨实验室查询。",
            "parameters": {
                "type": "object",
                "properties": {
                    "lab_id": {
                        "type": "integer",
                        "description": "可选，实验室ID；未指定实验室时省略此参数以跨实验室查询"
                    },
                    "name":{
                        "type": "string",
                        "description": "设备名称关键字，支持模糊匹配；例如“高端显卡”可传“显卡”"
                    }
                }
            }
        }
    }
]

def run_tool(db: Session,tool_name: str, tool_args: str)->str:
    try:
        args = json.loads(tool_args or "{}")
    except json.jsonDecodeError as e:
        raise CustomException(message=f"工具参数解析失败:{str(e)}")

    try:
        if tool_name == "list_open_labs":
            name = (args.get("name") or "").strip()
            lab_list = lab_service.get_lab_list(db=db,page=1,page_size=10,name=name,status=1)
            rows = [
                {
                    "id": lab.id,
                    "name": lab.name,
                    "location": lab.location,
                    "capacity": lab.capacity,
                    "open_time": lab.open_time,
                    "close_time": lab.close_time,
                }
                for lab in lab_list.labs
            ]
            return json.dumps({"total":lab_list.total,"labs":rows}, ensure_ascii=False)
    
        if tool_name == "list_open_equipments":
            lab_id = args.get("lab_id")
            if lab_id is not None:
                lab_id = int(lab_id)
            name = (args.get("name") or "").strip()
            page = 1
            page_size = 100
            rows = []
            total = 0
            while True:
                equ_list = equ_service.get_equipment_list(
                    db=db,
                    page=page,
                    page_size=page_size,
                    lab_id=lab_id,
                    name=name,
                    status=1,
                )
                total = equ_list.total
                rows.extend(
                    {
                        "id": equ.id,
                        "name": equ.name,
                        "lab_id": equ.lab_id,
                        "lab_name": equ.lab_name,
                        "specification": equ.specification,
                        "quantity": equ.quantity,
                        "status": equ.status,
                    }
                    for equ in equ_list.equipments
                )
                if not equ_list.equipments or len(rows) >= total:
                    break
                page += 1
            return json.dumps(
                {"total": total, "equipments": rows, "has_more": len(rows) < total},
                ensure_ascii=False,
            )

        return json.dumps({"message":f"工具{tool_name}未实现"}, ensure_ascii=False)
        
    except Exception as e:
        raise CustomException(message=f"工具调用失败:{str(e)}")

def get_client():
    if not settings.DEEPSPEEK_API_KEY or not settings.DEEPSPEEK_BASE_URL:
        raise CustomException(message="模型配置失败，请检查环境变量")
    client = OpenAI(
        api_key=settings.DEEPSPEEK_API_KEY,
        base_url=settings.DEEPSPEEK_BASE_URL
    )
    return client

def chat_with_model(db: Session,data: ChatRequest) -> str:
    messages = data.messages
    if not messages:
        raise CustomException(message="对话列表为空")

    history = []
    for message in messages:
        if message.role in ['user','assistant'] and message.content.strip():
            history.append({"role": message.role, "content": message.content.strip()})
    if not history:
        raise CustomException(message="对话列表为空")

    question = next((message["content"] for message in reversed(history) if message["role"] == "user" and message["content"].strip()), 
         ""
    )

    knowledge = kb_service.search(query=question) if question else ""  # This line seems to be incomplete and may need to be corrected or removed.
    system_propmt = SYSTEM_PROMPT
    if knowledge:
        system_propmt += f"\n\n下面是检索到的实验室资料:\n{knowledge}\n\n请根据资料回答问题。"

    client = get_client()

    messages = [ChatMessage(role="system", content=system_propmt), *history]

    try:
        for _ in range(3):
            response = client.chat.completions.create(
                model = settings.DEEPSPEEK_MODEL_NAME,
                messages = messages,
                tools=TOOL,
                tool_choice="auto",
            )
            message = response.choices[0].message
            tool_calls = message.tool_calls or []
            if not tool_calls:
                content = message.content
                if not content or not content.strip():
                    raise CustomException(message="模型返回内容为空")
                return content
            
            messages.append(
                {"role": "assistant", 
                        "content": message.content or "", 
                        "tool_calls": [
                            {
                            "id": tool_call.id,
                            "type": "function",
                            "function": {
                                "name": tool_call.function.name,
                                "arguments": tool_call.function.arguments
                            }
                        } for tool_call in tool_calls
                    ],
                }
            )

            for tool_call in tool_calls:
                res = run_tool(db=db,tool_name=tool_call.function.name,tool_args=tool_call.function.arguments)
                messages.append({"role": "tool", "content": res, "tool_call_id": tool_call.id})

        response = client.chat.completions.create(
            model=settings.DEEPSPEEK_MODEL_NAME,
            messages=messages,
        )
        content = response.choices[0].message.content
        if not content or not content.strip():
            raise CustomException(message="模型完成工具查询后未返回文本")
        return content

    except Exception as e:
        raise CustomException(message=f"模型调用失败,请稍后重试：{str(e)}")

