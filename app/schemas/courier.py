from pydantic import BaseModel, Field
from pydantic.v1 import ConfigDict

from app.schemas.enums import CourierStatus


class CourierCreate(BaseModel):
    courier_name: str = Field(min_length=1, max_length=100)
    courier_status: CourierStatus = CourierStatus.available


class CourierRead(BaseModel):
    courier_id: int
    courier_name: str
    courier_status: CourierStatus

    model_config = ConfigDict(from_attributes=True)


