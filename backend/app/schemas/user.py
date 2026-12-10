from pydantic import BaseModel, ConfigDict


class PasswordUpdateRequest(BaseModel):
    old_password: str
    new_password: str


class UserProfileUpdateRequest(BaseModel):
    realname: str | None = None
    email: str | None = None
    mobile: str | None = None
    avatar: str | None = None


class UserUpdateRequest(UserProfileUpdateRequest):
    role: str | None = None
    status: int | None = None


class UserCreateRequest(BaseModel):
    username: str
    password: str
    realname: str | None = None
    email: str | None = None
    mobile: str | None = None
    avatar: str | None = None
    role: str = "student"
    status: int = 1


class UserResponse(BaseModel):
    id: int
    username: str
    realname: str
    role: str
    email: str | None = None
    mobile: str | None = None
    avatar: str | None = None
    status: int

    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    total: int = 0
    users: list[UserResponse]
