from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Courier


async def create(
    session: AsyncSession,
    name: str,
    status: str,
    user_id: int | None = None,
) -> Courier:
    """Insert a courier and return the persisted object."""
    courier = Courier(name=name, status=status, user_id=user_id)
    session.add(courier)
    await session.flush()
    return courier

async def get_by_id(session: AsyncSession, courier_id: int) -> Courier | None:
    """Return a courier by primary key."""
    return await session.get(Courier, courier_id)

async def get_all(session: AsyncSession) -> list[Courier]:
    """Return all couriers ordered by id."""
    couriers = await session.execute(select(Courier).order_by(Courier.id))
    return list(couriers.scalars().all())


async def get_available(session: AsyncSession) -> list[Courier]:
    """Return couriers whose status is available."""
    result = await session.execute(
        select(Courier).where(Courier.status == "available").order_by(Courier.id)
    )
    return list(result.scalars().all())

async def find_available_for_update(session: AsyncSession) -> Courier | None:
    """Lock one available courier, skipping locked rows."""
    result = await session.execute(select(Courier).where(Courier.status == "available").order_by(Courier.id).limit(1).with_for_update(skip_locked=True))
    return result.scalars().first()

async def get_by_user_id(session: AsyncSession, user_id: int) -> Courier | None:
    """Return the courier linked to a user id."""
    result = await session.execute(
        select(Courier).where(Courier.user_id == user_id)
    )
    return result.scalar_one_or_none()
