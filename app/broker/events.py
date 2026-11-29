from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field

ORDER_CREATED_QUEUE = "order.created"


class OrderCreatedEvent(BaseModel):
    event_type: Literal["order.created"] = "order.created"
    order_id: int
    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
