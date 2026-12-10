from fastapi import APIRouter, Depends

from app.common.response import StandardResponse
from app.schemas.user import (
    PasswordUpdateRequest,
    UserCreateRequest,
    UserProfileUpdateRequest,
    UserUpdateRequest,
)
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_admin, get_current_user
from app.models.user import User
from app.services import user_service
from app.database import get_db

router = APIRouter(prefix="/user", tags=["用户管理"])


@router.get("/info")
def get_user_info(user: User = Depends(get_current_user)):
    return StandardResponse.success(
        message="获取用户信息成功",
        data=user_service.get_user_info(user)
    )

@router.put("/me")
def update_user_info(data:UserProfileUpdateRequest,
                     current_user:User=Depends(get_current_user),
                     db: Session = Depends(get_db)
                     ):
    res = user_service.update_user_info(db,current_user,data)
    return StandardResponse.success(
            message="修改用户信息成功",
            data=res
        )

@router.put("/password")
def update_password(data:PasswordUpdateRequest,
                     current_user:User=Depends(get_current_user),
                     db: Session = Depends(get_db)
                     ):
    user_service.update_password(db,current_user,data)
    return StandardResponse.success(
            message="修改密码成功",
        )

@router.get("/list")
def get_user_list(page:int=1,page_size:int=10,
                  username:str|None=None,
                  current_user:User = Depends(get_current_admin),
                  db: Session = Depends(get_db)
                  ):
    res = user_service.get_user_list(db,page,page_size,username)
    return StandardResponse.success(
            message="获取用户列表成功",
            data=res
        )

@router.post("/create")
def create_user(data:UserCreateRequest,
                current_user:User = Depends(get_current_admin),
                db: Session = Depends(get_db)
                ):
    res = user_service.create_user(db,data)
    return StandardResponse.success(
            message="创建用户成功",
            data=res
        )

@router.put("/{user_id}")
def update_user(user_id:int,data:UserUpdateRequest,
                current_user:User = Depends(get_current_admin),
                db: Session = Depends(get_db)
                ):
    res = user_service.update_user(db,user_id,data)
    return StandardResponse.success(
            message="更新用户信息成功",
            data=res
        )

@router.delete("/{user_id}")
def delete_user(user_id:int,
                current_user:User = Depends(get_current_admin),
                db: Session = Depends(get_db)
                ):
    user_service.delete_user(db,user_id,current_user)
    return StandardResponse.success(
            message="删除用户成功",
        )