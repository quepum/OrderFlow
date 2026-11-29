from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field

ORDER_CREATED_QUEUE = "order.created"


class OrderCreatedEvent(BaseModel):
    """Message published when a new order is created."""
    event_type: Literal["order.created"] = "order.created"
    order_id: int
    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
