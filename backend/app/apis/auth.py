
from app.database import get_db
from app.schemas.auth import LoginRequest, RegisterRequest
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.common.response import StandardResponse
from app.services import auth_service


router = APIRouter(prefix="/auth", tags=["认证管理"])

@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    # 调用登录服务
    result = auth_service.login(db, data)
    return StandardResponse.success(
        message="登录成功",
        data=result
    )

@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    # 调用注册服务
    auth_service.register(db, data)
    return StandardResponse.success(message="注册成功")
