import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.api.auth import auth_router, users_router
from app.api.couriers import router as courier_router
from app.api.health import router as health_router
from app.api.orders import router as order_router
from app.broker.rabbitmq import RabbitMQBroker
from app.core.exception_handlers import register_exception_handlers
from app.core.redis import create_redis_client

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create shared clients on startup and close them on shutdown."""
    app.state.redis = create_redis_client()

    broker = RabbitMQBroker()
    try:
        await broker.connect()
        app.state.broker = broker
    except Exception as exc:
        # RabbitMQ is optional for the rest of the API. If it is down,
        # orders are still created; the event is skipped until stage 10.
        logger.warning("RabbitMQ is unavailable: %s", exc)
        app.state.broker = None

    try:
        yield
    finally:
        if app.state.broker is not None:
            await app.state.broker.close()
        await app.state.redis.aclose()


app = FastAPI(title="OrderFlow API", lifespan=lifespan)

register_exception_handlers(app)
app.include_router(health_router)
app.include_router(courier_router)
app.include_router(order_router)
app.include_router(auth_router)
app.include_router(users_router)


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
