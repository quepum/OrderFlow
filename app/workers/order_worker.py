import asyncio
import logging

import aio_pika
from aio_pika.abc import AbstractIncomingMessage
from redis.asyncio import Redis

from app.broker.events import ORDER_CREATED_QUEUE, OrderCreatedEvent
from app.core.config import settings
from app.core.exceptions import ConflictError
from app.core.redis import create_redis_client
from app.db import SessionLocal
from app.repositories import order as order_repo
from app.schemas.enums import OrderStatus
from app.services.order_service import OrderService

logger = logging.getLogger(__name__)


async def handle_message(
    message: AbstractIncomingMessage,
    redis: Redis,
) -> None:
    """Process one order.created message and assign the order."""
    async with message.process(requeue=False):
        event = OrderCreatedEvent.model_validate_json(message.body)

        async with SessionLocal() as session:
            order = await order_repo.get_by_id(session, event.order_id)

            if order is None:
                logger.warning("Order %s not found; skip", event.order_id)
                return

            if order.status not in (
                OrderStatus.created.value,
                OrderStatus.searching_courier.value,
            ):
                logger.info(
                    "Order %s is already %s; skip",
                    event.order_id,
                    order.status,
                )
                return

            try:
                await OrderService(session).assign(event.order_id, redis)
                logger.info("Order %s assigned", event.order_id)
            except ConflictError as exc:
                # No courier / locked courier. Retry and DLQ are stage 9.
                logger.warning(
                    "Order %s was not assigned: %s",
                    event.order_id,
                    exc,
                )
                return


async def main() -> None:
    """Run the RabbitMQ consumer until interrupted."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    queue = await channel.declare_queue(ORDER_CREATED_QUEUE, durable=True)

    redis = create_redis_client()
    try:
        await queue.consume(lambda message: handle_message(message, redis))
        logger.info("Worker is consuming %s", ORDER_CREATED_QUEUE)
        await asyncio.Future()
    finally:
        await redis.aclose()
        await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
