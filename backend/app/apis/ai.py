
import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.models.user import User
from app.dependencies.auth import get_current_user
from app.database import get_db
from app.schemas.ai import ChatRequest
from app.common.response import StandardResponse
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["AI接口"])


@router.post("/chat")
def chat_with_model(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    message = ai_service.chat_with_model(
        db=db,
        data=data,
        current_user=current_user,
    )
    return StandardResponse.success(
        data=message
    )


@router.post("/chat/stream")
async def stream_chat_with_model(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    async def event_stream():
        async for event in ai_service.stream_chat_with_model(
            db=db,
            data=data,
            current_user=current_user,
        ):
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )