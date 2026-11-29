import logging

from fastapi import APIRouter, Depends, status
from redis.asyncio import Redis

from app.api.deps import get_broker, get_order_service, get_redis, require_role
from app.broker.rabbitmq import RabbitMQBroker
from app.models import User
from app.schemas.enums import UserRole
from app.schemas.order import OrderCreate, OrderEventResponse, OrderRead
from app.services.order_service import OrderService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create(
        order_data: OrderCreate,
        service: OrderService = Depends(get_order_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager)),
        broker: RabbitMQBroker | None = Depends(get_broker),
) -> OrderRead:
    """Create an order and publish order.created."""
    order = await service.create(order_data.title)

    if broker is None:
        logger.warning(
            "RabbitMQ is unavailable; order.created for order %s was not published",
            order.id,
        )
    else:
        try:
            await broker.publish_order_created(order.id)
        except Exception:
            logger.exception(
                "Failed to publish order.created for order %s",
                order.id,
            )

    return OrderRead.model_validate(order)


@router.get("", response_model=list[OrderRead])
async def get_all(
        service: OrderService = Depends(get_order_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager))
) -> list[OrderRead]:
    """Return all orders."""
    orders_lst = await service.get_all()
    return [OrderRead.model_validate(order) for order in orders_lst]

@router.get("/my", response_model=list[OrderRead])
async def get_my(
        service: OrderService = Depends(get_order_service),
        current_user: User = Depends(require_role(UserRole.courier))
) -> list[OrderRead]:
    """Return orders assigned to the current courier."""
    orders_lst = await service.get_my_orders(current_user.id)
    return [OrderRead.model_validate(order) for order in orders_lst]

@router.get("/{order_id}", response_model=OrderRead)
async def get_by_id(
        order_id: int,
        service: OrderService = Depends(get_order_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager))
) -> OrderRead:
    """Return an order by id."""
    order = await service.get_by_id(order_id)
    return OrderRead.model_validate(order)


@router.post("/{order_id}/assign", response_model=OrderRead)
async def assign(
        order_id: int,
        service: OrderService = Depends(get_order_service),
        _: User = Depends(require_role(UserRole.manager, UserRole.admin)),
        redis: Redis = Depends(get_redis),
) -> OrderRead:
    """Assign an available online courier to an order."""
    order = await service.assign(order_id, redis)
    return OrderRead.model_validate(order)


@router.post("/{order_id}/complete", response_model=OrderRead)
async def complete(
        order_id: int,
        service: OrderService = Depends(get_order_service),
        current_user: User = Depends(require_role(UserRole.courier))
) -> OrderRead:
    """Complete an order assigned to the current courier."""
    order = await service.complete(order_id, current_user.id)
    return OrderRead.model_validate(order)


@router.post("/{order_id}/cancel", response_model=OrderRead)
async def cancel(
        order_id: int,
        service: OrderService = Depends(get_order_service),
        _: User = Depends(require_role(UserRole.manager, UserRole.admin))
) -> OrderRead:
    """Cancel an order."""
    order = await service.cancel(order_id)
    return OrderRead.model_validate(order)


@router.post("/{order_id}/accept", response_model=OrderRead)
async def accept(
        order_id: int,
        service: OrderService = Depends(get_order_service),
        current_user: User = Depends(require_role(UserRole.courier))
) -> OrderRead:
    """Accept an order assigned to the current courier."""
    order = await service.accept(order_id, current_user.id)
    return OrderRead.model_validate(order)


@router.get("/{order_id}/events", response_model=list[OrderEventResponse])
async def get_events(
        order_id: int,
        service: OrderService = Depends(get_order_service),
        _: User = Depends(require_role(UserRole.admin, UserRole.manager))
) -> list[OrderEventResponse]:
    """Return the event history of an order."""
    events = await service.get_events(order_id)
    return [OrderEventResponse.model_validate(e) for e in events]
