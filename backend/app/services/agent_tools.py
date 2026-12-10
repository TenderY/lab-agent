import json

from langchain_core.tools import BaseTool, tool
from pydantic import ValidationError

from app.common.exceptions import CustomException
from app.database import SessionLocal
from app.schemas.reservation import ReservationCreateRequest
from app.services import equ_service, kb_service, lab_service, reservation_service


def _json_result(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)


def build_tools(current_user_id: int) -> list[BaseTool]:
    @tool
    def search_lab_docs(query: str) -> str:
        """检索实验室规章、开放时间和设备使用说明。"""
        return kb_service.search(query=query) or "没有检索到相关资料"

    @tool
    def list_open_labs(name: str = "") -> str:
        """查询开放的实验室，可按名称关键字筛选。"""
        with SessionLocal() as db:
            lab_list = lab_service.get_lab_list(
                db=db,
                page=1,
                page_size=20,
                name=name.strip() or None,
                status=1,
            )
        return _json_result(
            {
                "total": lab_list.total,
                "labs": [
                    {
                        "id": lab.id,
                        "name": lab.name,
                        "location": lab.location,
                        "capacity": lab.capacity,
                        "open_time": lab.open_time,
                        "close_time": lab.close_time,
                    }
                    for lab in lab_list.labs
                ],
                "has_more": lab_list.total > len(lab_list.labs),
            }
        )

    @tool
    def list_open_equipments(
        lab_id: int | None = None, name: str = ""
    ) -> str:
        """查询启用设备；可按名称和实验室筛选，不提供实验室ID时跨实验室查询。"""
        with SessionLocal() as db:
            equipment_list = equ_service.get_equipment_list(
                db=db,
                page=1,
                page_size=100,
                lab_id=lab_id,
                name=name.strip() or None,
                status=1,
            )
        return _json_result(
            {
                "total": equipment_list.total,
                "equipments": [
                    {
                        "id": equipment.id,
                        "name": equipment.name,
                        "lab_id": equipment.lab_id,
                        "lab_name": equipment.lab_name,
                        "specification": equipment.specification,
                        "quantity": equipment.quantity,
                    }
                    for equipment in equipment_list.equipments
                ],
                "has_more": equipment_list.total > len(equipment_list.equipments),
            }
        )

    @tool
    def list_my_reservations(status: str = "") -> str:
        """查询当前登录用户自己的预约，可按状态筛选：pending待审核、approved已通过、rejected已拒绝、cancelled已取消。"""
        status_codes = {
            "pending": reservation_service.STATUS_PENDING,
            "approved": reservation_service.STATUS_APPROVED,
            "rejected": reservation_service.STATUS_REJECTED,
            "cancelled": reservation_service.STATUS_CANCELLED,
        }
        normalized_status = status.strip().lower()
        if normalized_status and normalized_status not in status_codes:
            raise CustomException(message="预约状态筛选值无效")

        with SessionLocal() as db:
            result = reservation_service.get_user_reservations(
                db=db,
                user_id=current_user_id,
                page=1,
                page_size=20,
                status=status_codes.get(normalized_status),
            )

        status_names = {
            reservation_service.STATUS_PENDING: "待审核",
            reservation_service.STATUS_APPROVED: "已通过",
            reservation_service.STATUS_REJECTED: "已拒绝",
            reservation_service.STATUS_CANCELLED: "已取消",
        }
        return _json_result(
            {
                "total": result.total,
                "has_more": result.total > len(result.reservations),
                "reservations": [
                    {
                        "id": reservation.id,
                        "lab_name": reservation.lab_name,
                        "equipment_name": reservation.equipment_name,
                        "date": reservation.date,
                        "start_time": reservation.start_time,
                        "end_time": reservation.end_time,
                        "status": status_names.get(reservation.status, "未知状态"),
                        "remark": reservation.remark,
                    }
                    for reservation in result.reservations
                ],
            }
        )

    @tool
    def prepare_lab_reservation(
        lab_id: int,
        date: str,
        start_time: str,
        end_time: str,
        equipment_id: int | None = None,
        remark: str | None = None,
    ) -> str:
        """校验预约时间、开放时段、设备和冲突后生成预览；不会提交预约。"""
        try:
            request = ReservationCreateRequest(
                lab_id=lab_id,
                equipment_id=equipment_id,
                date=date,
                start_time=start_time,
                end_time=end_time,
                remark=remark,
            )
        except ValidationError as exc:
            raise CustomException(message="预约信息格式不正确") from exc
        reservation_service.validate_reservation_time(request)

        with SessionLocal() as db:
            lab = lab_service.get_lab_by_id(db=db, lab_id=request.lab_id)
            if lab.status != 1:
                raise CustomException(message="该实验室已停用，无法预约")
            reservation_service.validate_lab_opening_hours(lab, request)

            equipment_name = None
            if request.equipment_id is not None:
                equipment = equ_service.get_equipment_by_id(
                    db=db, equipment_id=request.equipment_id
                )
                if equipment.lab_id != request.lab_id:
                    raise CustomException(message="所选设备不属于该实验室")
                if equipment.status != 1:
                    raise CustomException(message="该设备已停用，无法预约")
                equipment_name = equipment.name
            reservation_service.validate_reservation_conflict(db, request)

        return _json_result(
            {
                "ok": True,
                "submitted": False,
                "reservation": request.model_dump(),
                "lab_name": lab.name,
                "equipment_name": equipment_name,
            }
        )

    return [
        search_lab_docs,
        list_open_labs,
        list_open_equipments,
        list_my_reservations,
        prepare_lab_reservation,
    ]
