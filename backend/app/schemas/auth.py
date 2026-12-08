from pydantic import BaseModel

from app.schemas.user import UserResponse


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    realname: str | None = None


class LoginResponse(BaseModel):
    user: UserResponse
    token: str
