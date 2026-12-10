from datetime import date as date_type
from datetime import datetime

from sqlalchemy import or_, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.common.exceptions import CustomException
from app.models.equ import Equipment
from app.models.lab import Lab
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.reservation import (
    OccupiedSlot,
    OccupiedSlotsResponse,
    ReservationCreateRequest,
    ReservationListResponse,
    ReservationResponse,
)

STATUS_PENDING = 0
STATUS_APPROVED = 1
STATUS_REJECTED = 2
STATUS_CANCELLED = 3


def cancel_expired_pending_reservations(db: Session) -> None:
    """将已结束但仍待审核的预约自动转为已取消"""
    now = datetime.now()
    try:
        result = db.execute(
            update(Reservation)
            .where(
                Reservation.status == STATUS_PENDING,
                or_(
                    Reservation.date < now.strftime("%Y-%m-%d"),
                    (
                        (Reservation.date == now.strftime("%Y-%m-%d"))
                        & (Reservation.start_time <= now.strftime("%H:%M"))
                    ),
                ),
            )
            .values(status=STATUS_CANCELLED)
        )
        if result.rowcount:
            db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="清理过期预约失败，请稍后重试") from exc


def _to_response(reservation: Reservation) -> ReservationResponse:
    """将预约模型转换为响应对象，并补充关联名称"""
    response = ReservationResponse.model_validate(reservation)
    response.username = reservation.user.username if reservation.user else None
    response.realname = reservation.user.realname if reservation.user else None
    response.lab_name = reservation.lab.name if reservation.lab else None
    response.equipment_name = reservation.equipment.name if reservation.equipment else None
    return response


def get_reservation_info(reservation: Reservation) -> ReservationResponse:
    """获取预约信息"""
    return _to_response(reservation)


def _base_query(db: Session):
    return db.query(Reservation).options(
        joinedload(Reservation.user),
        joinedload(Reservation.lab),
        joinedload(Reservation.equipment),
    )


def get_reservation_by_id(db: Session, reservation_id: int) -> Reservation:
    reservation = _base_query(db).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise CustomException(message="预约记录不存在")
    return reservation


def _find_conflict(
    db: Session,
    lab_id: int,
    equipment_id: int | None,
    reserve_date: str,
    start_time: str,
    end_time: str,
    exclude_id: int | None = None,
) -> Reservation | None:
    query = db.query(Reservation).filter(
        Reservation.lab_id == lab_id,
        Reservation.date == reserve_date,
        Reservation.status.in_([STATUS_PENDING, STATUS_APPROVED]),
        Reservation.start_time < end_time,
        Reservation.end_time > start_time,
    )
    if equipment_id is None:
        query = query.filter(Reservation.equipment_id.is_(None))
    else:
        query = query.filter(Reservation.equipment_id == equipment_id)
    if exclude_id is not None:
        query = query.filter(Reservation.id != exclude_id)
    return query.first()


def validate_lab_opening_hours(
    lab: Lab, data: ReservationCreateRequest
) -> None:
    if lab.open_time and lab.close_time and (
        data.start_time < lab.open_time or data.end_time > lab.close_time
    ):
        raise CustomException(
            message=f"预约时间需在实验室开放时间 {lab.open_time}-{lab.close_time} 内"
        )


def validate_reservation_time(data: ReservationCreateRequest) -> None:
    try:
        reserve_date = datetime.strptime(data.date, "%Y-%m-%d").date()
    except ValueError as exc:
        raise CustomException(message="预约日期格式不正确") from exc
    if reserve_date < date_type.today():
        raise CustomException(message="不能预约过去的日期")

    try:
        start_time = datetime.strptime(data.start_time, "%H:%M").time()
        end_time = datetime.strptime(data.end_time, "%H:%M").time()
    except ValueError as exc:
        raise CustomException(message="预约时间格式不正确") from exc
    if end_time <= start_time:
        raise CustomException(message="结束时间必须晚于开始时间")

    now = datetime.now()
    if reserve_date == now.date() and datetime.combine(reserve_date, start_time) <= now:
        raise CustomException(message="不能预约当前时间之前的时段")


def validate_reservation_conflict(
    db: Session, data: ReservationCreateRequest
) -> None:
    conflict = _find_conflict(
        db,
        data.lab_id,
        data.equipment_id,
        data.date,
        data.start_time,
        data.end_time,
    )
    if conflict:
        raise CustomException(message="该时间段已被预约，请选择其他时间")


def get_occupied_slots(
    db: Session, reserve_date: str, lab_ids: list[int] | None = None
) -> OccupiedSlotsResponse:
    """获取指定日期各个实验室已被占用的时间段"""
    cancel_expired_pending_reservations(db)
    try:
        datetime.strptime(reserve_date, "%Y-%m-%d")
    except ValueError as exc:
        raise CustomException(message="日期格式不正确") from exc

    query = db.query(Reservation).filter(
        Reservation.date == reserve_date,
        Reservation.status.in_([STATUS_PENDING, STATUS_APPROVED]),
    )
    if lab_ids:
        query = query.filter(Reservation.lab_id.in_(lab_ids))

    slots: dict[int, list[OccupiedSlot]] = {lab_id: [] for lab_id in lab_ids or []}
    for item in query.order_by(Reservation.start_time).all():
        slots.setdefault(item.lab_id, []).append(
            OccupiedSlot(
                start_time=item.start_time,
                end_time=item.end_time,
                equipment_id=item.equipment_id,
                equipment_name=item.equipment.name if item.equipment else None,
            )
        )
    return OccupiedSlotsResponse(date=reserve_date, slots=slots)


def create_reservation(
    db: Session, user: User, data: ReservationCreateRequest
) -> ReservationResponse:
    """学生创建预约"""
    cancel_expired_pending_reservations(db)
    validate_reservation_time(data)

    lab = db.query(Lab).filter(Lab.id == data.lab_id).first()
    if not lab:
        raise CustomException(message="实验室不存在")
    if lab.status != 1:
        raise CustomException(message="该实验室已停用，无法预约")
    validate_lab_opening_hours(lab, data)

    if data.equipment_id is not None:
        equipment = db.query(Equipment).filter(Equipment.id == data.equipment_id).first()
        if not equipment:
            raise CustomException(message="所选设备不存在")
        if equipment.lab_id != data.lab_id:
            raise CustomException(message="所选设备不属于该实验室")
        if equipment.status != 1:
            raise CustomException(message="该设备已停用，无法预约")

    validate_reservation_conflict(db, data)

    reservation = Reservation(user_id=user.id, status=STATUS_PENDING, **data.model_dump())
    try:
        db.add(reservation)
        db.commit()
        db.refresh(reservation)
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="提交预约失败，请稍后重试") from exc
    return _to_response(reservation)


def get_user_reservations(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 10,
    status: int | None = None,
) -> ReservationListResponse:
    """获取当前用户的预约列表"""
    cancel_expired_pending_reservations(db)
    skip = (page - 1) * page_size
    query = _base_query(db).filter(Reservation.user_id == user_id)
    if status is not None:
        query = query.filter(Reservation.status == status)
    total = query.count()
    reservations = (
        query.order_by(Reservation.date.desc(), Reservation.start_time.desc())
        .offset(skip)
        .limit(page_size)
        .all()
    )
    return ReservationListResponse(
        total=total, reservations=[_to_response(item) for item in reservations]
    )


def get_reservation_list(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    user_id: int | None = None,
    lab_id: int | None = None,
    status: int | None = None,
    date: str | None = None,
    keyword: str | None = None,
) -> ReservationListResponse:
    """获取全部预约列表（管理员）"""
    cancel_expired_pending_reservations(db)
    skip = (page - 1) * page_size
    query = _base_query(db)
    if user_id is not None:
        query = query.filter(Reservation.user_id == user_id)
    if lab_id is not None:
        query = query.filter(Reservation.lab_id == lab_id)
    if status is not None:
        query = query.filter(Reservation.status == status)
    if date:
        query = query.filter(Reservation.date == date)
    if keyword:
        query = query.join(Reservation.user).filter(
            or_(
                User.username.like(f"%{keyword}%"),
                User.realname.like(f"%{keyword}%"),
            )
        )
    total = query.count()
    reservations = (
        query.order_by(Reservation.date.desc(), Reservation.start_time.desc())
        .offset(skip)
        .limit(page_size)
        .all()
    )
    return ReservationListResponse(
        total=total, reservations=[_to_response(item) for item in reservations]
    )


def update_reservation_status(
    db: Session, reservation_id: int, status: int
) -> ReservationResponse:
    """审核预约（通过/拒绝）"""
    cancel_expired_pending_reservations(db)
    reservation = get_reservation_by_id(db, reservation_id)
    if reservation.status == STATUS_CANCELLED:
        raise CustomException(message="已取消的预约不能审核")
    if reservation.status == status:
        raise CustomException(message="预约已处于该状态")

    if status == STATUS_APPROVED:
        conflict = _find_conflict(
            db,
            reservation.lab_id,
            reservation.equipment_id,
            reservation.date,
            reservation.start_time,
            reservation.end_time,
            exclude_id=reservation_id,
        )
        if conflict:
            raise CustomException(message="该时间段已被其他预约占用，无法通过")

    reservation.status = status
    try:
        db.commit()
        db.refresh(reservation)
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="更新预约状态失败，请稍后重试") from exc
    return _to_response(reservation)


def cancel_reservation(
    db: Session, reservation_id: int, user: User
) -> ReservationResponse:
    """取消预约（本人或管理员）"""
    reservation = get_reservation_by_id(db, reservation_id)
    if reservation.user_id != user.id and user.role != "admin":
        raise CustomException(message="无权取消他人的预约", code=403)
    if reservation.status == STATUS_CANCELLED:
        raise CustomException(message="该预约已取消")
    if reservation.status == STATUS_REJECTED:
        raise CustomException(message="已拒绝的预约无法取消")
    try:
        reservation_end = datetime.strptime(
            f"{reservation.date} {reservation.end_time}", "%Y-%m-%d %H:%M"
        )
    except ValueError as exc:
        raise CustomException(message="预约记录日期或时间格式无效") from exc
    if reservation_end <= datetime.now():
        raise CustomException(message="预约时段已结束，不能取消")

    reservation.status = STATUS_CANCELLED
    try:
        db.commit()
        db.refresh(reservation)
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="取消预约失败，请稍后重试") from exc
    return _to_response(reservation)


def delete_reservation(db: Session, reservation_id: int) -> None:
    """删除预约记录（管理员）"""
    reservation = get_reservation_by_id(db, reservation_id)
    try:
        db.delete(reservation)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise CustomException(message="删除预约失败，请稍后重试") from exc
