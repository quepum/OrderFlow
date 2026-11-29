from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import CourierStatus


class CourierCreate(BaseModel):
    """Payload for manual courier creation."""
    name: str = Field(min_length=1, max_length=100)
    status: CourierStatus = CourierStatus.available


class CourierRead(BaseModel):
    """Public courier representation."""
    id: int
    name: str
    status: CourierStatus

    model_config = ConfigDict(from_attributes=True)


