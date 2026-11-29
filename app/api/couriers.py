from fastapi import APIRouter, Depends, Response, status
from redis.asyncio import Redis

from app.api.deps import get_courier_service, get_redis, require_role
from app.models import User
from app.schemas.courier import CourierCreate, CourierRead
from app.schemas.enums import UserRole
from app.services.courier_service import CourierService

router = APIRouter(prefix="/couriers", tags=["couriers"])

@router.post("", response_model=CourierRead, status_code=status.HTTP_201_CREATED)
async def create(
        courier_data: CourierCreate,
        service: CourierService  = Depends(get_courier_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager))
) -> CourierRead:
    """Create a courier profile manually."""
    courier = await service.create(courier_data.name, courier_data.status)
    return CourierRead.model_validate(courier)

@router.get("", response_model=list[CourierRead])
async def get_all(
        service: CourierService  = Depends(get_courier_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager))
) -> list[CourierRead]:
    """Return all courier profiles."""
    couriers_lst = await service.get_all()
    return [CourierRead.model_validate(c) for c in couriers_lst]

@router.post("/me/heartbeat", status_code=status.HTTP_204_NO_CONTENT)
async def heartbeat(
        service: CourierService = Depends(get_courier_service),
        current_user: User = Depends(require_role(UserRole.courier)),
        redis: Redis = Depends(get_redis),
) -> Response:
    """Refresh the courier's online presence in Redis."""
    await service.heartbeat(current_user.id, redis)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/available", response_model=list[CourierRead])
async def get_available(
        service: CourierService = Depends(get_courier_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager)),
        redis: Redis = Depends(get_redis),
) -> list[CourierRead]:
    """Return available couriers using a short-lived cache."""
    return await service.get_available(redis)


@router.get("/{courier_id}", response_model=CourierRead)
async def get_by_id(
        courier_id: int,
        service: CourierService  = Depends(get_courier_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager))
) -> CourierRead:
    """Return a courier profile by id."""
    courier = await service.get_by_id(courier_id)
    return CourierRead.model_validate(courier)