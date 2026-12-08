from typing import TYPE_CHECKING

from app.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Text

if TYPE_CHECKING:
    from app.models.equ import Equipment
    from app.models.reservation import Reservation

class Lab(Base):
    __tablename__ = "labs"
    __table_args__ = {"comment": "实验室信息表"}

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, comment="实验室名称")
    location: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="实验室位置")
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0, comment="实验室容量")
    open_time: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="开放时间")
    close_time: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="关闭时间")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="实验室描述")
    img: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="实验室图片")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态 0-禁用 1-启用")

    equipments: Mapped[list["Equipment"]] = relationship(
        "Equipment", back_populates="lab", cascade="all, delete-orphan"
    )

    reservations: Mapped[list["Reservation"]] = relationship(
        "Reservation", back_populates="lab", cascade="all, delete-orphan"
    )
