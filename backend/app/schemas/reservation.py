from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReservationCreateRequest(BaseModel):
    lab_id: int
    equipment_id: int | None = None
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="预约日期 YYYY-MM-DD")
    start_time: str = Field(pattern=r"^\d{2}:\d{2}$", description="开始时间 HH:MM")
    end_time: str = Field(pattern=r"^\d{2}:\d{2}$", description="结束时间 HH:MM")
    remark: str | None = Field(default=None, max_length=255)


class ReservationStatusUpdateRequest(BaseModel):
    status: int = Field(ge=1, le=2, description="1-已通过 2-已拒绝")


class ReservationResponse(BaseModel):
    id: int
    user_id: int
    username: str | None = None
    realname: str | None = None
    lab_id: int
    lab_name: str | None = None
    equipment_id: int | None = None
    equipment_name: str | None = None
    date: str
    start_time: str
    end_time: str
    remark: str | None = None
    status: int
    create_time: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ReservationListResponse(BaseModel):
    total: int = 0
    reservations: list[ReservationResponse]


class OccupiedSlot(BaseModel):
    start_time: str
    end_time: str
    equipment_id: int | None = None
    equipment_name: str | None = None


class OccupiedSlotsResponse(BaseModel):
    date: str
    slots: dict[int, list[OccupiedSlot]]
