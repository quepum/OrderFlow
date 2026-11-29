import json

from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    ForbiddenError,
    NotFoundError,
    ServiceUnavailableError,
)
from app.core.redis import (
    AVAILABLE_COURIERS_CACHE_KEY,
    AVAILABLE_COURIERS_CACHE_TTL_SECONDS,
    COURIER_ONLINE_TTL_SECONDS,
    courier_online_key,
)
from app.models import Courier
from app.repositories import courier as courier_repo
from app.schemas.courier import CourierRead


class CourierService:
    """Courier creation, lookup, presence and availability."""
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, name: str, status: str) -> Courier:
        """Create and persist a courier profile."""
        courier = await courier_repo.create(session=self.session, name=name, status=status)
        await self.session.commit()
        await self.session.refresh(courier)
        return courier

    async def get_by_id(self, id: int) -> Courier:
        """Return a courier or raise NotFoundError."""
        courier = await courier_repo.get_by_id(self.session, id)
        if courier is None:
            raise NotFoundError("Courier not found")
        return courier

    async def get_all(self) -> list[Courier]:
        """Return all courier profiles."""
        return await courier_repo.get_all(self.session)

    async def heartbeat(self, user_id: int, redis: Redis) -> None:
        """Refresh the courier's Redis online key."""
        courier = await courier_repo.get_by_user_id(self.session, user_id)
        if courier is None:
            raise ForbiddenError("User is not a courier")

        try:
            await redis.set(
                courier_online_key(courier.id),
                "1",
                ex=COURIER_ONLINE_TTL_SECONDS,
            )
        except RedisError as exc:
            raise ServiceUnavailableError("Redis is unavailable") from exc

    async def get_available(self, redis: Redis) -> list[CourierRead]:
        """Return available couriers, falling back to the database."""
        try:
            cached = await redis.get(AVAILABLE_COURIERS_CACHE_KEY)
        except RedisError:
            cached = None

        if cached:
            return [
                CourierRead.model_validate(item)
                for item in json.loads(cached)
            ]

        couriers = await courier_repo.get_available(self.session)
        result = [CourierRead.model_validate(courier) for courier in couriers]

        try:
            payload = json.dumps(
                [item.model_dump(mode="json") for item in result]
            )
            await redis.set(
                AVAILABLE_COURIERS_CACHE_KEY,
                payload,
                ex=AVAILABLE_COURIERS_CACHE_TTL_SECONDS,
            )
        except RedisError:
            pass

        return result