from fastapi import APIRouter, status, Depends

from app.api.deps import get_courier_service
from app.schemas.courier import CourierCreate, CourierRead
from app.services.courier_service import CourierService
router = APIRouter(prefix="/couriers", tags=["couriers"])

@router.post("", response_model=CourierRead, status_code=status.HTTP_201_CREATED)
async def create(courier_data: CourierCreate, service: CourierService  = Depends(get_courier_service)) -> CourierRead:
    courier = await service.create(courier_data.name, courier_data.status)
    return CourierRead.model_validate(courier)

@router.get("", response_model=list[CourierRead])
async def get_all(service: CourierService  = Depends(get_courier_service)) -> list[CourierRead]:
    couriers_lst = await service.get_all()
    return [CourierRead.model_validate(c) for c in couriers_lst]

@router.get("/{courier_id}", response_model=CourierRead)
async def get_by_id(courier_id: int, service: CourierService  = Depends(get_courier_service)) -> CourierRead:
    courier = await service.get_by_id(courier_id)
    return CourierRead.model_validate(courier)