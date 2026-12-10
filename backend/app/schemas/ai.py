from pydantic import BaseModel

class ChatMessage(BaseModel):
    role: str
    content: str
    reservation_confirmation_token: str | None = None

class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    