from pydantic import BaseModel, Field
from pydantic.v1 import ConfigDict

from app.schemas.enums import CourierStatus


class CourierCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    status: CourierStatus = CourierStatus.available


class CourierRead(BaseModel):
    id: int
    name: str
    status: CourierStatus

    model_config = ConfigDict(from_attributes=True)


