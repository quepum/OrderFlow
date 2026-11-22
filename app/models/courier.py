from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Courier(Base):
    __tablename__ = 'couriers'
    __table_args__ = (
        CheckConstraint("status IN ('available', 'busy', 'offline')", name="ck_courier_status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="available")
