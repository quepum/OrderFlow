from fastapi import APIRouter, status, HTTPException

from app.schemas.courier import CourierCreate, CourierRead
from app.storage import create_courier, list_couriers, get_courier_by_id

router = APIRouter(prefix="/couriers", tags=["couriers"])

@router.post("", response_model=CourierRead, status_code=status.HTTP_201_CREATED)
async def create(courier_data: CourierCreate) -> CourierRead:
    courier = create_courier(courier_data.courier_name, courier_data.courier_status)
    return CourierRead.model_validate(courier)

@router.get("", response_model=list[CourierRead])
async def get_all() -> list[CourierRead]:
    couriers_lst = list_couriers()
    return [CourierRead.model_validate(c) for c in couriers_lst]

@router.get("/{courier_id}", response_model=CourierRead)
async def get_by_id(courier_id: int) -> CourierRead:
    courier = get_courier_by_id(courier_id)
    if courier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return CourierRead.model_validate(courier)