from app.database import get_db
from app.models.user import User
from app.utils.jwt import decode_access_token
from fastapi import Depends, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.common.exceptions import CustomException

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", scheme_name="JWT")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db))->User:
    """获取当前普通用户"""
    try:
        payload = decode_access_token(token)
        user_id = payload.get("user_id")
        if not user_id:
            raise CustomException(
                message="Token无效",
                code=status.HTTP_401_UNAUTHORIZED,
            )
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise CustomException(
                message="用户不存在",
                code=status.HTTP_404_NOT_FOUND,
            )
        if user.status == 0:
            raise CustomException(
                message="用户已被禁用",
                code=status.HTTP_403_FORBIDDEN,
            )
        return user
        
    except CustomException:
        raise
    except Exception:
        raise CustomException(
            message="Token无效",
            code=status.HTTP_401_UNAUTHORIZED,
        )

def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """获取当前管理员用户"""
    if current_user.role != "admin":
        raise CustomException(
            message="权限不足",
            code=status.HTTP_403_FORBIDDEN,
        )
    return current_user
