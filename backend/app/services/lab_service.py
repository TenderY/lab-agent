from app.models.lab import Lab
from app.models.reservation import Reservation
from app.schemas.lab import (
    LabCreateRequest,
    LabListResponse,
    LabResponse,
    LabUpdateRequest,
)
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.common.exceptions import CustomException


def get_lab_info(lab: Lab) -> LabResponse:
    """获取实验室信息"""
    return LabResponse.model_validate(lab)

def get_lab_by_id(db: Session, lab_id: int) -> Lab:
    """根据实验室ID获取实验室"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise CustomException(message="实验室不存在")
    return lab

def get_lab_by_name(db: Session, name: str) -> Lab:
    """根据名称获取实验室"""
    lab = db.query(Lab).filter(Lab.name == name).first()
    if not lab:
        raise CustomException(message="实验室不存在")
    return lab

def get_lab_list(db: Session, page: int = 1, page_size: int = 10, name: str | None = None, status: int | None = None) -> LabListResponse:
    """获取实验室列表"""
    skip = (page - 1) * page_size
    query = db.query(Lab)
    if name:
        query = query.filter(Lab.name.like(f"%{name}%"))
    if status is not None:
        query = query.filter(Lab.status == status)
    total = query.count()
    labs = query.order_by(Lab.id.desc()).offset(skip).limit(page_size).all()
    return LabListResponse(total=total, labs=[LabResponse.model_validate(lab) for lab in labs])

def create_lab(db: Session, data: LabCreateRequest) -> LabResponse:
    """创建实验室"""
    if db.query(Lab).filter(Lab.name == data.name).first():
        raise CustomException(message="实验室名称已存在")
    lab = Lab(
        **data.model_dump(exclude_none=True)
    )
    try:
        db.add(lab)
        db.commit()
        db.refresh(lab)
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="创建实验室失败，请稍后重试") from exc
    return LabResponse.model_validate(lab)

def update_lab(db: Session, lab_id: int, data: LabUpdateRequest) -> LabResponse:
    """更新实验室信息"""
    lab = get_lab_by_id(db, lab_id)
    lab_dict = data.model_dump(exclude_none=True)
    new_name = lab_dict.get("name")
    if new_name and db.query(Lab).filter(Lab.name == new_name, Lab.id != lab_id).first():
        raise CustomException(message="实验室名称已存在")
    for field, value in lab_dict.items():
        setattr(lab, field, value)
    try:
        db.commit()
        db.refresh(lab)
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="更新实验室信息失败，请稍后重试") from exc
    return LabResponse.model_validate(lab)

def delete_lab(db: Session, lab_id: int):
    """删除实验室"""
    lab = get_lab_by_id(db, lab_id)
    if db.query(Reservation.id).filter(Reservation.lab_id == lab_id).first():
        raise CustomException(message="该实验室存在预约记录，无法删除；可将实验室停用")
    try:
        db.delete(lab)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="删除实验室失败，请稍后重试") from exc