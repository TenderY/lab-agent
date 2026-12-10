from collections.abc import AsyncIterator

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.ai import ChatMessage, ChatRequest
from app.services.agent_service import chat_with_agent, stream_agent


def chat_with_model(
    db: Session,
    data: ChatRequest,
    current_user: User,
) -> ChatMessage:
    return chat_with_agent(
        db=db,
        data=data,
        current_user=current_user,
    )


async def stream_chat_with_model(
    db: Session,
    data: ChatRequest,
    current_user: User,
) -> AsyncIterator[dict]:
    async for event in stream_agent(
        db=db,
        data=data,
        current_user=current_user,
    ):
        yield event
