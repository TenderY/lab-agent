from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.common.exceptions import CustomException
from app.models.equ import Equipment
from app.models.lab import Lab
from app.schemas.equ import (
    EquipmentCreateRequest,
    EquipmentListResponse,
    EquipmentResponse,
    EquipmentUpdateRequest,
)


def _to_response(equipment: Equipment) -> EquipmentResponse:
    """将设备模型转换为响应对象，并补充所属实验室名称"""
    response = EquipmentResponse.model_validate(equipment)
    response.lab_name = equipment.lab.name if equipment.lab else None
    return response


def _get_lab_or_raise(db: Session, lab_id: int) -> Lab:
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise CustomException(message="所属实验室不存在")
    return lab


def _ensure_name_available(
    db: Session, lab_id: int, name: str, exclude_id: int | None = None
) -> None:
    query = db.query(Equipment).filter(
        Equipment.lab_id == lab_id, Equipment.name == name
    )
    if exclude_id is not None:
        query = query.filter(Equipment.id != exclude_id)
    if query.first():
        raise CustomException(message="该实验室下已存在同名设备")


def get_equipment_info(equipment: Equipment) -> EquipmentResponse:
    """获取设备信息"""
    return _to_response(equipment)


def get_equipment_by_id(db: Session, equipment_id: int) -> Equipment:
    """根据设备ID获取设备"""
    equipment = (
        db.query(Equipment)
        .options(joinedload(Equipment.lab))
        .filter(Equipment.id == equipment_id)
        .first()
    )
    if not equipment:
        raise CustomException(message="设备不存在")
    return equipment


def get_equipment_list(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    name: str | None = None,
    lab_id: int | None = None,
    status: int | None = None,
) -> EquipmentListResponse:
    """获取设备列表"""
    skip = (page - 1) * page_size
    query = db.query(Equipment).options(joinedload(Equipment.lab))
    if name:
        query = query.filter(Equipment.name.like(f"%{name}%"))
    if lab_id is not None:
        query = query.filter(Equipment.lab_id == lab_id)
    if status is not None:
        query = query.filter(Equipment.status == status)
    total = query.count()
    equipments = query.order_by(Equipment.id.desc()).offset(skip).limit(page_size).all()
    return EquipmentListResponse(
        total=total, equipments=[_to_response(item) for item in equipments]
    )


def create_equipment(db: Session, data: EquipmentCreateRequest) -> EquipmentResponse:
    """创建设备"""
    _get_lab_or_raise(db, data.lab_id)
    _ensure_name_available(db, data.lab_id, data.name)
    equipment = Equipment(**data.model_dump(exclude_none=True))
    try:
        db.add(equipment)
        db.commit()
        db.refresh(equipment)
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="创建设备失败，请稍后重试") from exc
    return _to_response(equipment)


def update_equipment(
    db: Session, equipment_id: int, data: EquipmentUpdateRequest
) -> EquipmentResponse:
    """更新设备信息"""
    equipment = get_equipment_by_id(db, equipment_id)
    updates = data.model_dump(exclude_none=True)

    lab_id = updates.get("lab_id", equipment.lab_id)
    if "lab_id" in updates:
        _get_lab_or_raise(db, lab_id)

    name = updates.get("name", equipment.name)
    _ensure_name_available(db, lab_id, name, exclude_id=equipment_id)

    for field, value in updates.items():
        setattr(equipment, field, value)
    try:
        db.commit()
        db.refresh(equipment)
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="更新设备信息失败，请稍后重试") from exc
    return _to_response(equipment)


def delete_equipment(db: Session, equipment_id: int) -> None:
    """删除设备"""
    equipment = get_equipment_by_id(db, equipment_id)
    try:
        db.delete(equipment)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="删除设备失败，请稍后重试") from exc
