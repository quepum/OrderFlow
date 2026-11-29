from sqlalchemy import CheckConstraint, String, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Courier(Base):
    __tablename__ = 'couriers'
    __table_args__ = (
        CheckConstraint("status IN ('available', 'busy', 'offline')", name="ck_courier_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), unique=True, nullable=True)
    name: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="available")
