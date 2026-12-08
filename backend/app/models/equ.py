from typing import TYPE_CHECKING

from app.database import Base
from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.lab import Lab
    from app.models.reservation import Reservation


class Equipment(Base):
    __tablename__ = "equipments"
    __table_args__ = {"comment": "实验室设备表"}

    lab_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("labs.id"), nullable=False, comment="实验室ID"
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, comment="设备名称")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="设备描述")
    img: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="设备图片")
    specification: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="设备规格")
    quantity: Mapped[int | None] = mapped_column(Integer, nullable=True, default=1, comment="设备数量")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态 0-禁用 1-启用")

    lab: Mapped["Lab"] = relationship("Lab", back_populates="equipments")

    reservations: Mapped[list["Reservation"]] = relationship(
        "Reservation", back_populates="equipment"
    )
