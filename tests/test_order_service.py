import pytest

from app.core.exceptions import ConflictError
from app.models import Courier, Order
from app.services.order_service import OrderService


@pytest.mark.asyncio
async def test_assign_online_courier(session, fake_redis) -> None:
    courier = Courier(name="Test courier", status="available")
    order = Order(title="Test order")
    session.add_all([courier, order])
    await session.commit()

    result = await OrderService(session).assign(order.id, fake_redis)

    assert result.status == "assigned"
    assert result.courier_id == courier.id
    assert not any(key.startswith("lock:") for key in fake_redis.data)


@pytest.mark.asyncio
async def test_assign_offline_courier_is_rejected(session, fake_redis) -> None:
    courier = Courier(name="Offline courier", status="available")
    order = Order(title="Offline order")
    session.add_all([courier, order])
    await session.commit()
    order_id = order.id

    fake_redis.online = False

    with pytest.raises(ConflictError):
        await OrderService(session).assign(order_id, fake_redis)

    await session.rollback()
    refreshed = await session.get(Order, order_id)
    assert refreshed is not None
    assert refreshed.status == "created"
