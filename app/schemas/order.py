from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import OrderStatus


class OrderCreate(BaseModel):
    """Payload for creating an order."""
    title: str = Field(min_length=1, max_length=100)

class OrderRead(BaseModel):
    """Public order representation."""
    id: int
    title: str
    status: OrderStatus
    courier_id: int | None = None

    model_config = ConfigDict(from_attributes=True)

class OrderEventResponse(BaseModel):
    """Public order event representation."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    event_type: str
    payload: dict[str, Any]
    created_at: datetime