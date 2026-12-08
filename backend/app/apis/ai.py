
from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session

from app.models.user import User
from app.dependencies.auth import get_current_user
from app.database import get_db
from app.schemas.ai import ChatRequest,ChatMessage
from app.common.response import StandardResponse
from app.services import ai_service

router = APIRouter(prefix="/ai",tags=["AI接口"])

@router.post("/chat")
def chat_with_model(data:ChatRequest,current_user: User = Depends(get_current_user),db:Session = Depends(get_db)):
    content = ai_service.chat_with_model(db=db,data=data)
    return StandardResponse.success(
        data=ChatMessage(role="assistant",content=content)
    )