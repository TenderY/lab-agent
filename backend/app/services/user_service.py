
from app.models.user import User
from app.models.reservation import Reservation
from app.schemas.user import (
    PasswordUpdateRequest,
    UserCreateRequest,
    UserListResponse,
    UserProfileUpdateRequest,
    UserResponse,
    UserUpdateRequest,
)
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.utils.password import verify_password,hash_password
from app.common.exceptions import CustomException

PASSWORD_MIN_LENGTH = 6
PASSWORD_MAX_LENGTH = 20


def get_user_info(user:User) -> UserResponse:
    """获取用户信息"""
    return UserResponse.model_validate(user)

def update_user_info(db:Session,user:User,data:UserProfileUpdateRequest):
    """更新用户信息"""
    user_dict = data.model_dump(
        exclude_none=True,
        include={"realname", "email", "mobile", "avatar"},
    )
    for field,value in user_dict.items():
        setattr(user,field,value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)

def update_password(db:Session,user:User,data:PasswordUpdateRequest):
    """修改密码"""
    if not data.old_password:
        raise CustomException(message="请输入原密码")
    if not verify_password(data.old_password,user.password):
        raise CustomException(message="原密码错误")
    if data.new_password != data.new_password.strip():
        raise CustomException(message="新密码不能包含首尾空格")
    if len(data.new_password) < PASSWORD_MIN_LENGTH or len(data.new_password) > PASSWORD_MAX_LENGTH:
        raise CustomException(message=f"新密码长度需在 {PASSWORD_MIN_LENGTH}-{PASSWORD_MAX_LENGTH} 位之间")
    if data.old_password == data.new_password:
        raise CustomException(message="新密码不能与原密码相同")

    user.password = hash_password(data.new_password)
    try:
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="修改密码失败，请稍后重试") from exc

def get_user_by_id(db:Session,user_id:int) -> User:
    """根据用户ID获取用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise CustomException(message="用户不存在")
    return user

def get_user_by_username(db:Session,username:str) -> User:
    """根据用户名获取用户"""
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise CustomException(message="用户不存在")
    return user

def get_user_list(db:Session,page:int=1,page_size:int=10,username:str |None = None) -> UserListResponse:
    """获取用户列表"""
    skip = (page - 1) * page_size
    query = db.query(User).filter(User.role != "admin")
    if username:
        query = query.filter(User.username.like(f"%{username}%"))
    total = query.count()
    users = query.order_by(User.id.desc()).offset(skip).limit(page_size).all()
    return UserListResponse(
        total=total,
        users=[UserResponse.model_validate(user) for user in users],
    )

def create_user(db:Session,data:UserCreateRequest) -> UserResponse:
    """创建用户"""
    if db.query(User).filter(User.username == data.username).first():
        raise CustomException(message="用户名已存在")
    user = User(
        username=data.username,
        password=hash_password(data.password),
        realname=data.realname or data.username,
        email=data.email,
        mobile=data.mobile,
        avatar=data.avatar,
        role=data.role,
        status=data.status
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)

def update_user(db:Session,user_id:int,data:UserUpdateRequest) -> UserResponse:
    """更新用户信息"""
    user = get_user_by_id(db,user_id)
    user_dict = data.model_dump(exclude_none=True, exclude={"role", "status"})
    for field,value in user_dict.items():
        setattr(user,field,value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)

def delete_user(db:Session,user_id:int,current_user:User):
    """删除用户"""
    if user_id == current_user.id:
        raise CustomException(message="不能删除当前登录用户")
    user = get_user_by_id(db,user_id)
    if db.query(Reservation.id).filter(Reservation.user_id == user_id).first():
        raise CustomException(message="该用户存在预约记录，无法删除")
    db.delete(user)
    db.commit()