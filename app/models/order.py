from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Order(Base):
    """Order with lifecycle state and optional courier."""
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("status IN ('created', 'assigned', 'cancelled', 'completed', 'accepted', 'searching_courier')", name="ck_order_status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="created")
    courier_id: Mapped[int | None] = mapped_column(ForeignKey("couriers.id", ondelete="SET NULL"), nullable=True, default=None)
