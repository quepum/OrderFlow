from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Order


async def create(session: AsyncSession, title: str) -> Order:
    """Insert an order and return it."""
    order = Order(title=title)
    session.add(order)
    await session.flush()
    return order

async def get_by_id(session: AsyncSession, order_id: int) -> Order | None:
    """Return an order by primary key."""
    return await session.get(Order, order_id)

async def get_by_courier_id(session: AsyncSession, courier_id: int) -> list[Order]:
    """Return orders assigned to a courier, newest first."""
    orders = await session.execute(select(Order).where(Order.courier_id == courier_id).order_by(Order.id.desc()))
    return list(orders.scalars().all())

async def get_by_id_for_update(session: AsyncSession, order_id: int) -> Order | None:
    """Lock and return an order for assignment."""
    result = await session.execute(select(Order).where(Order.id == order_id).with_for_update())
    return result.scalars().first()

async def get_all(session: AsyncSession) -> list[Order]:
    """Return all orders ordered by id."""
    orders = await session.execute(select(Order).order_by(Order.id))
    return list(orders.scalars().all())
