import logging
from typing import Any

from app.broker.events import ORDER_CREATED_QUEUE, OrderCreatedEvent
from app.core.config import settings

logger = logging.getLogger(__name__)


class RabbitMQBroker:
    """Small wrapper around aio-pika used by the API process.

    aio-pika is imported lazily so the API can start before the dependency
    is installed or while RabbitMQ is temporarily unavailable.
    """

    def __init__(self) -> None:
        self._connection: Any = None
        self._channel: Any = None

    async def connect(self) -> None:
        """Connect to RabbitMQ and declare the durable order queue."""
        try:
            import aio_pika
        except ImportError as exc:
            raise RuntimeError("aio-pika is not installed") from exc

        self._connection = await aio_pika.connect_robust(
            settings.rabbitmq_url,
            timeout=5,
        )
        self._channel = await self._connection.channel()
        await self._channel.declare_queue(ORDER_CREATED_QUEUE, durable=True)

    async def close(self) -> None:
        """Close the RabbitMQ connection and reset state."""
        if self._connection is not None:
            await self._connection.close()
            self._connection = None
            self._channel = None

    @property
    def is_connected(self) -> bool:
        """Return True when the broker has an active channel."""
        return self._channel is not None

    async def publish_order_created(self, order_id: int) -> None:
        """Publish a persistent order.created message."""
        if self._channel is None:
            raise RuntimeError("RabbitMQ is not connected")

        import aio_pika

        event = OrderCreatedEvent(order_id=order_id)
        message = aio_pika.Message(
            body=event.model_dump_json().encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )
        await self._channel.default_exchange.publish(
            message,
            routing_key=ORDER_CREATED_QUEUE,
        )
