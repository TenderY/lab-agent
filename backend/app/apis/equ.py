from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.response import StandardResponse
from app.database import get_db
from app.dependencies.auth import get_current_admin, get_current_user
from app.models.user import User
from app.schemas.equ import EquipmentCreateRequest, EquipmentUpdateRequest
from app.services import equ_service

router = APIRouter(prefix="/equ", tags=["设备管理"])


@router.get("/list")
def get_equipment_list(
    page: int = 1,
    page_size: int = 10,
    name: str | None = None,
    lab_id: int | None = None,
    status: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = equ_service.get_equipment_list(db, page, page_size, name, lab_id, status)
    return StandardResponse.success(message="获取设备列表成功", data=res)


@router.get("/{equipment_id}")
def get_equipment_detail(
    equipment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    equipment = equ_service.get_equipment_by_id(db, equipment_id)
    return StandardResponse.success(
        message="获取设备详情成功",
        data=equ_service.get_equipment_info(equipment),
    )


@router.post("/create")
def create_equipment(
    data: EquipmentCreateRequest,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    res = equ_service.create_equipment(db, data)
    return StandardResponse.success(message="创建设备成功", data=res)


@router.put("/{equipment_id}")
def update_equipment(
    equipment_id: int,
    data: EquipmentUpdateRequest,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    res = equ_service.update_equipment(db, equipment_id, data)
    return StandardResponse.success(message="更新设备信息成功", data=res)


@router.delete("/{equipment_id}")
def delete_equipment(
    equipment_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    equ_service.delete_equipment(db, equipment_id)
    return StandardResponse.success(message="删除设备成功")
