from redis.asyncio import Redis

from app.core.config import settings

COURIER_ONLINE_TTL_SECONDS = 60
AVAILABLE_COURIERS_CACHE_KEY = "couriers:available"
AVAILABLE_COURIERS_CACHE_TTL_SECONDS = 5
COURIER_LOCK_TTL_SECONDS = 10

_RELEASE_LOCK_SCRIPT = """
if redis.call('get', KEYS[1]) == ARGV[1] then
    return redis.call('del', KEYS[1])
end
return 0
"""


def courier_online_key(courier_id: int) -> str:
    """Return the Redis key for a courier's online flag."""
    return f"courier:{courier_id}:online"


def courier_lock_key(courier_id: int) -> str:
    """Return the Redis key for a courier lock."""
    return f"lock:courier:{courier_id}"


async def release_lock(redis: Redis, key: str, token: str) -> None:
    """Delete a lock only if it is still owned by this token."""
    await redis.eval(_RELEASE_LOCK_SCRIPT, 1, key, token)


def create_redis_client() -> Redis:
    """Create the application-wide async Redis client.

    The client is lazy: it does not open a connection until the first command,
    so the API can start even if Redis is temporarily unavailable.
    """
    return Redis.from_url(
        settings.redis_url,
        decode_responses=True,
    )
