from fastapi import APIRouter, status, HTTPException

from app.schemas.enums import OrderStatus, CourierStatus
from app.storage import create_order, list_orders, get_order_by_id, find_available_courier, get_courier_by_id

from app.schemas.order import OrderCreate, OrderRead

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create(order_data: OrderCreate) -> OrderRead:
    order = create_order(order_data.order_title)
    return OrderRead.model_validate(order)

@router.get("", response_model=list[OrderRead])
async def get_all() -> list[OrderRead]:
    orders_lst = list_orders()
    return [OrderRead.model_validate(order) for order in orders_lst]

@router.get("/{order_id}", response_model=OrderRead)
async def get_by_id(order_id: int) -> OrderRead:
    order = get_order_by_id(order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/assign", response_model=OrderRead)
async def assign(order_id: int) -> OrderRead:
    order = get_order_by_id(order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.order_status != OrderStatus.created:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only created orders can be assigned")

    courier = find_available_courier()
    if courier is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No available courier")

    courier.courier_status = CourierStatus.busy
    order.order_status = OrderStatus.assigned
    order.courier_id = courier.courier_id
    return OrderRead.model_validate(order)

@router.post("/{order_id}/complete", response_model=OrderRead)
async def complete(order_id: int) -> OrderRead:
    order = get_order_by_id(order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.order_status != OrderStatus.assigned:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order not assigned")

    if order.courier_id is not None:
        courier = get_courier_by_id(order.courier_id)
        if courier is not None:
            courier.courier_status = CourierStatus.available

    order.order_status = OrderStatus.completed
    return OrderRead.model_validate(order)

@router.post("/{order_id}/cancel", response_model=OrderRead)
async def cancel(order_id: int) -> OrderRead:
    order = get_order_by_id(order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.order_status not in (OrderStatus.created, OrderStatus.assigned):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order cannot be cancelled")

    if order.courier_id is not None:
        courier = get_courier_by_id(order.courier_id)
        if courier is not None:
            courier.courier_status = CourierStatus.available
        order.courier_id = None

    order.order_status = OrderStatus.cancelled
    return OrderRead.model_validate(order)
