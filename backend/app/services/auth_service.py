from sqlalchemy.orm import Session
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest
from app.schemas.user import UserResponse
from app.models.user import User
from app.utils.jwt import encode_access_token
from app.common.exceptions import CustomException
from app.utils.password import hash_password,verify_password
from fastapi import status


def login(db:Session, data:LoginRequest):
    # 查询用户
    user = db.query(User).filter(User.username == data.username).first()
    # 验证用户名和密码
    if not user or not verify_password(data.password, user.password):
        raise CustomException(
            message="用户名或密码错误",
            code=status.HTTP_401_UNAUTHORIZED,
        )
    # 验证用户状态
    if user.status == 0:
        raise CustomException(
            message="用户已被禁用",
            code=status.HTTP_403_FORBIDDEN,
        )
    # 生成Token
    access_token = encode_access_token(user.id)

    return LoginResponse(
        user=UserResponse.model_validate(user),
        token=access_token
    )

def register(db:Session, data:RegisterRequest):
    # 查询用户是否存在
    user = db.query(User).filter(User.username == data.username).first()
    if user:
        raise CustomException(
            message="账号已存在",
            code=status.HTTP_400_BAD_REQUEST,
        )
    # 创建用户
    new_user = User(
        username=data.username,
        password=hash_password(data.password),
        realname=data.realname or data.username,
        role="student",
        status=1
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    # return UserResponse.model_validate(new_user)

