import secrets

from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.core.redis import (
    COURIER_LOCK_TTL_SECONDS,
    courier_lock_key,
    courier_online_key,
    release_lock,
)
from app.models import Courier, Order, OrderEvent
from app.repositories import courier as courier_repo
from app.repositories import order as order_repo
from app.repositories import order_event as event_repo
from app.schemas.enums import CourierStatus, OrderEventType, OrderStatus
from app.services.state_machine import ensure_transition


class OrderService:
    """Order lifecycle, assignment and event history."""
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def _get_order(self, order_id: int) -> Order:
        order = await order_repo.get_by_id(self.session, order_id)
        if order is None:
            raise NotFoundError("Order not found")
        return order

    async def _add_event(
        self,
        order_id: int,
        event_type: OrderEventType,
        payload: dict[str, object] | None = None,
    ) -> None:
        await event_repo.create(
            self.session,
            order_id,
            event_type.value,
            payload,
        )

    async def _commit_and_refresh(self, order: Order) -> Order:
        await self.session.commit()
        await self.session.refresh(order)
        return order

    async def _get_current_courier(self, user_id: int) -> Courier:
        courier = await courier_repo.get_by_user_id(self.session, user_id)
        if courier is None:
            raise ForbiddenError("User is not a courier")
        return courier

    async def create(self, title: str) -> Order:
        """Create an order and its order_created event."""
        order = await order_repo.create(self.session, title)
        await self._add_event(order.id, OrderEventType.order_created)
        return await self._commit_and_refresh(order)

    async def get_by_id(self, order_id: int) -> Order:
        """Return an order or raise NotFoundError."""
        return await self._get_order(order_id)

    async def get_all(self) -> list[Order]:
        """Return all orders."""
        return await order_repo.get_all(self.session)

    async def get_my_orders(self, user_id: int) -> list[Order]:
        """Return orders assigned to the current courier."""
        courier = await self._get_current_courier(user_id)
        return await order_repo.get_by_courier_id(self.session, courier.id)

    async def get_events(self, order_id: int) -> list[OrderEvent]:
        """Return order events after checking the order exists."""
        await self._get_order(order_id)
        return await event_repo.list_by_order(self.session, order_id)

    async def assign(
        self,
        order_id: int,
        redis: Redis | None = None,
    ) -> Order:
        """Assign an online courier under row locks."""
        order = await order_repo.get_by_id_for_update(self.session, order_id)
        if order is None:
            raise NotFoundError("Order not found")

        if order.status not in (
            OrderStatus.created.value,
            OrderStatus.searching_courier.value,
        ):
            raise ConflictError("Order is not available for assignment")

        courier = await courier_repo.find_available_for_update(self.session)
        if courier is None:
            raise ConflictError("No available courier")

        # Redis is an auxiliary check: if it is down, Postgres remains
        # the source of truth and the assignment is allowed.
        if redis is not None:
            try:
                online = await redis.exists(courier_online_key(courier.id))
            except RedisError:
                online = True
            if not online:
                raise ConflictError("No online courier")

        lock_key = courier_lock_key(courier.id)
        lock_token = secrets.token_urlsafe(16)
        lock_acquired = False

        if redis is not None:
            try:
                acquired = await redis.set(
                    lock_key,
                    lock_token,
                    nx=True,
                    ex=COURIER_LOCK_TTL_SECONDS,
                )
            except RedisError:
                # Redis is down: degrade to Postgres row locks only.
                acquired = None
            else:
                if not acquired:
                    raise ConflictError("Courier is locked")
                lock_acquired = True

        try:
            if order.status == OrderStatus.created.value:
                ensure_transition(order.status, OrderStatus.searching_courier)
                order.status = OrderStatus.searching_courier.value
                await self._add_event(order.id, OrderEventType.search_started)

            ensure_transition(current=order.status, target=OrderStatus.assigned)
            order.status = OrderStatus.assigned.value
            order.courier_id = courier.id
            courier.status = CourierStatus.busy.value

            await self._add_event(
                order.id,
                OrderEventType.courier_assigned,
                {"courier_id": courier.id},
            )
            return await self._commit_and_refresh(order)
        finally:
            if lock_acquired and redis is not None:
                try:
                    await release_lock(redis, lock_key, lock_token)
                except RedisError:
                    pass

    async def accept(self, order_id: int, user_id: int) -> Order:
        """Accept an order assigned to the current courier."""
        order = await self._get_order(order_id)
        courier = await self._get_current_courier(user_id)

        if order.courier_id != courier.id:
            raise ForbiddenError("Order is not assigned to this courier")

        ensure_transition(order.status, OrderStatus.accepted)

        order.status = OrderStatus.accepted.value
        await self._add_event(order.id, OrderEventType.order_accepted)
        return await self._commit_and_refresh(order)

    async def complete(self, order_id: int, user_id: int) -> Order:
        """Complete the current courier's order."""
        order = await self._get_order(order_id)
        courier = await self._get_current_courier(user_id)

        if order.courier_id != courier.id:
            raise ForbiddenError("Order is not assigned to this courier")

        ensure_transition(order.status, OrderStatus.completed)

        if order.courier_id is not None:
            assigned_courier = await courier_repo.get_by_id(self.session, order.courier_id)
            if assigned_courier is not None:
                assigned_courier.status = CourierStatus.available.value

        order.status = OrderStatus.completed.value
        await self._add_event(order.id, OrderEventType.order_completed)
        return await self._commit_and_refresh(order)

    async def cancel(self, order_id: int) -> Order:
        """Cancel an order and release its courier."""
        order = await self._get_order(order_id)
        ensure_transition(order.status, OrderStatus.cancelled)

        if order.courier_id is not None:
            courier = await courier_repo.get_by_id(self.session, order.courier_id)
            if courier is not None:
                courier.status = CourierStatus.available.value
            order.courier_id = None

        order.status = OrderStatus.cancelled.value
        await self._add_event(order.id, OrderEventType.order_cancelled)
        return await self._commit_and_refresh(order)

