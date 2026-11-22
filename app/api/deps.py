from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.services.courier_service import CourierService
from app.services.order_service import OrderService


def get_courier_service(session: AsyncSession = Depends(get_session)) -> CourierService:
    return CourierService(session)

def get_order_service(session: AsyncSession = Depends(get_session)) -> OrderService:
    return OrderService(session)