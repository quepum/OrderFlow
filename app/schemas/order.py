from pydantic import BaseModel, Field
from pydantic.v1 import ConfigDict

from app.schemas.enums import OrderStatus


class OrderCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)

class OrderRead(BaseModel):
    id: int
    title: str
    status: OrderStatus
    courier_id: int | None = None

    model_config = ConfigDict(from_attributes=True)