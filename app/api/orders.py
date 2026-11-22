from fastapi import APIRouter, status, Depends

from app.api.deps import get_order_service
from app.schemas.order import OrderCreate, OrderRead, OrderEventResponse
from app.services.order_service import OrderService


router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create(order_data: OrderCreate, service: OrderService = Depends(get_order_service)) -> OrderRead:
    order = await service.create(order_data.title)
    return OrderRead.model_validate(order)

@router.get("", response_model=list[OrderRead])
async def get_all(service: OrderService  = Depends(get_order_service) )-> list[OrderRead]:
    orders_lst = await service.get_all()
    return [OrderRead.model_validate(order) for order in orders_lst]

@router.get("/{order_id}", response_model=OrderRead)
async def get_by_id(order_id: int, service: OrderService  = Depends(get_order_service)) -> OrderRead:
    order = await service.get_by_id(order_id)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/assign", response_model=OrderRead)
async def assign(order_id: int, service: OrderService  = Depends(get_order_service)) -> OrderRead:
    order = await service.assign(order_id)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/complete", response_model=OrderRead)
async def complete(order_id: int, service: OrderService  = Depends(get_order_service)) -> OrderRead:
    order = await service.complete(order_id)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/cancel", response_model=OrderRead)
async def cancel(order_id: int, service: OrderService  = Depends(get_order_service)) -> OrderRead:
    order = await service.cancel(order_id)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/accept", response_model=OrderRead)
async def accept(
    order_id: int,
    service: OrderService = Depends(get_order_service),
) -> OrderRead:
    order = await service.accept(order_id)
    return OrderRead.model_validate(order)


@router.get("/{order_id}/events", response_model=list[OrderEventResponse])
async def get_events(
    order_id: int,
    service: OrderService = Depends(get_order_service),
) -> list[OrderEventResponse]:
    events = await service.get_events(order_id)
    return [OrderEventResponse.model_validate(e) for e in events]