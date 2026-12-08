from fastapi import APIRouter, Depends

from app.common.response import StandardResponse
from app.dependencies.auth import get_current_admin, get_current_user
from app.models.user import User
from app.schemas.lab import LabCreateRequest, LabUpdateRequest
from app.services import lab_service
from sqlalchemy.orm import Session
from app.database import get_db

router = APIRouter(prefix="/lab", tags=["实验室管理"])


@router.get("/list")
def get_lab_list(page: int = 1, page_size: int = 10,
                 name: str | None = None,
                 status: int | None = None,
                 current_user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)
                 ):
    res = lab_service.get_lab_list(db, page, page_size, name, status)
    return StandardResponse.success(
        message="获取实验室列表成功",
        data=res
    )

@router.get("/{lab_id}")
def get_lab_detail(lab_id: int,
                   current_user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)
                   ):
    lab = lab_service.get_lab_by_id(db, lab_id)
    return StandardResponse.success(
        message="获取实验室详情成功",
        data=lab_service.get_lab_info(lab)
    )

@router.post("/create")
def create_lab(data: LabCreateRequest,
               current_user: User = Depends(get_current_admin),
               db: Session = Depends(get_db)
               ):
    res = lab_service.create_lab(db, data)
    return StandardResponse.success(
        message="创建实验室成功",
        data=res
    )

@router.put("/{lab_id}")
def update_lab(lab_id: int, data: LabUpdateRequest,
               current_user: User = Depends(get_current_admin),
               db: Session = Depends(get_db)
               ):
    res = lab_service.update_lab(db, lab_id, data)
    return StandardResponse.success(
        message="更新实验室信息成功",
        data=res
    )

@router.delete("/{lab_id}")
def delete_lab(lab_id: int,
               current_user: User = Depends(get_current_admin),
               db: Session = Depends(get_db)
               ):
    lab_service.delete_lab(db, lab_id)
    return StandardResponse.success(
        message="删除实验室成功"
    )
