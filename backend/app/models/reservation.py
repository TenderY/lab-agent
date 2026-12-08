from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.equ import Equipment
    from app.models.lab import Lab
    from app.models.user import User


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = {"comment": "实验室预约表"}

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id"), nullable=False, comment="用户ID"
    )
    lab_id: Mapped[int] = mapped_column(
        ForeignKey("labs.id"), nullable=False, comment="实验室ID"
    )
    equipment_id: Mapped[int | None] = mapped_column(
        ForeignKey("equipments.id"), nullable=True, comment="设备ID"
    )

    date: Mapped[str] = mapped_column(String(20), nullable=False, comment="预约日期")
    start_time: Mapped[str] = mapped_column(String(10), nullable=False, comment="预约开始时间")
    end_time: Mapped[str] = mapped_column(String(10), nullable=False, comment="预约结束时间")
    remark: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="备注")
    status: Mapped[int] = mapped_column(
        Integer, default=0, comment="状态 0-待审核 1-已通过 2-已拒绝 3-已取消"
    )

    user: Mapped["User"] = relationship("User", back_populates="reservations")
    lab: Mapped["Lab"] = relationship("Lab", back_populates="reservations")
    equipment: Mapped[Optional["Equipment"]] = relationship(
        "Equipment", back_populates="reservations"
    )
