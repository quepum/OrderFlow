from fastapi import APIRouter, status, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.enums import OrderStatus, CourierStatus
from app.schemas.order import OrderCreate, OrderRead
from app.repositories import order as repo
from app.repositories import courier as courier_repo


router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create(order_data: OrderCreate, session: AsyncSession = Depends(get_session)) -> OrderRead:
    order = await repo.create(session, order_data.title)
    await session.commit()
    await session.refresh(order)
    return OrderRead.model_validate(order)

@router.get("", response_model=list[OrderRead])
async def get_all(session: AsyncSession = Depends(get_session) )-> list[OrderRead]:
    orders_lst = await repo.get_all(session)
    return [OrderRead.model_validate(order) for order in orders_lst]

@router.get("/{order_id}", response_model=OrderRead)
async def get_by_id(order_id: int, session: AsyncSession = Depends(get_session)) -> OrderRead:
    order = await repo.get_by_id(session=session, order_id=order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/assign", response_model=OrderRead)
async def assign(order_id: int, session: AsyncSession = Depends(get_session)) -> OrderRead:
    order = await repo.get_by_id(session=session, order_id=order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.status != OrderStatus.created:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only created orders can be assigned")

    courier = await courier_repo.find_available(session)
    if courier is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No available courier")

    courier.status = CourierStatus.busy.value
    order.status = OrderStatus.assigned.value
    order.courier_id = courier.id

    await session.commit()
    await session.refresh(order)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/complete", response_model=OrderRead)
async def complete(order_id: int, session: AsyncSession = Depends(get_session)) -> OrderRead:
    order = await repo.get_by_id(session=session, order_id=order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.status != OrderStatus.assigned:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order not assigned")

    if order.courier_id is not None:
        courier = await courier_repo.get_by_id(session=session, courier_id=order.courier_id)
        if courier is not None:
            courier.status = CourierStatus.available.value

    order.status = OrderStatus.completed.value

    await session.commit()
    await session.refresh(order)
    return OrderRead.model_validate(order)

@router.post("/{order_id}/cancel", response_model=OrderRead)
async def cancel(order_id: int, session: AsyncSession = Depends(get_session)) -> OrderRead:
    order = await repo.get_by_id(session=session, order_id=order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.status not in (OrderStatus.created, OrderStatus.assigned):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order cannot be cancelled")

    if order.courier_id is not None:
        courier = await courier_repo.get_by_id(session=session, courier_id=order.courier_id)
        if courier is not None:
            courier.status = CourierStatus.available.value
        order.courier_id = None
    order.status = OrderStatus.cancelled.value

    await session.commit()
    await session.refresh(order)
    return OrderRead.model_validate(order)
