from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.exceptions import CustomException
from app.common.response import StandardResponse
from app.database import get_db
from app.dependencies.auth import get_current_admin, get_current_user
from app.models.user import User
from app.schemas.reservation import (
    ReservationCreateRequest,
    ReservationStatusUpdateRequest,
)
from app.services import reservation_service

router = APIRouter(prefix="/reservation", tags=["预约管理"])


@router.post("/create")
def create_reservation(
    data: ReservationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = reservation_service.create_reservation(db, current_user, data)
    return StandardResponse.success(message="预约提交成功，等待审核", data=res)


@router.get("/my")
def get_my_reservations(
    page: int = 1,
    page_size: int = 10,
    status: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = reservation_service.get_user_reservations(
        db, current_user.id, page, page_size, status
    )
    return StandardResponse.success(message="获取我的预约成功", data=res)


@router.get("/list")
def get_reservation_list(
    page: int = 1,
    page_size: int = 10,
    user_id: int | None = None,
    lab_id: int | None = None,
    status: int | None = None,
    date: str | None = None,
    keyword: str | None = None,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    res = reservation_service.get_reservation_list(
        db, page, page_size, user_id, lab_id, status, date, keyword
    )
    return StandardResponse.success(message="获取预约列表成功", data=res)


@router.get("/occupied")
def get_occupied_slots(
    date: str,
    lab_ids: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    parsed_ids: list[int] | None = None
    if lab_ids:
        try:
            parsed_ids = [int(item) for item in lab_ids.split(",") if item.strip()]
        except ValueError as exc:
            raise CustomException(message="lab_ids 参数格式不正确") from exc
    res = reservation_service.get_occupied_slots(db, date, parsed_ids)
    return StandardResponse.success(message="获取已预约时段成功", data=res)


@router.get("/{reservation_id}")
def get_reservation_detail(
    reservation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reservation = reservation_service.get_reservation_by_id(db, reservation_id)
    if reservation.user_id != current_user.id and current_user.role != "admin":
        raise CustomException(message="无权查看该预约", code=403)
    return StandardResponse.success(
        message="获取预约详情成功",
        data=reservation_service.get_reservation_info(reservation),
    )


@router.put("/{reservation_id}/status")
def update_reservation_status(
    reservation_id: int,
    data: ReservationStatusUpdateRequest,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    res = reservation_service.update_reservation_status(db, reservation_id, data.status)
    message = "预约已通过" if data.status == 1 else "预约已拒绝"
    return StandardResponse.success(message=message, data=res)


@router.put("/{reservation_id}/cancel")
def cancel_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = reservation_service.cancel_reservation(db, reservation_id, current_user)
    return StandardResponse.success(message="预约已取消", data=res)


@router.delete("/{reservation_id}")
def delete_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    reservation_service.delete_reservation(db, reservation_id)
    return StandardResponse.success(message="删除预约成功")
