from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import OrderEvent


async def create(
    session: AsyncSession,
    order_id: int,
    event_type: str,
    payload: dict[str, object] | None = None,
) -> OrderEvent:
    """Append an event to an order's history."""
    event = OrderEvent(
        order_id=order_id,
        event_type=event_type,
        payload=payload or {},
    )
    session.add(event)
    await session.flush()
    return event


async def list_by_order(
    session: AsyncSession,
    order_id: int,
) -> list[OrderEvent]:
    """Return an order's events in chronological order."""
    result = await session.execute(
        select(OrderEvent)
        .where(OrderEvent.order_id == order_id)
        .order_by(OrderEvent.id)
    )
    return list(result.scalars().all())