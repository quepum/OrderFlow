from collections.abc import Awaitable, Callable
from typing import cast

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.broker.rabbitmq import RabbitMQBroker
from app.core.exceptions import AuthenticationError, ForbiddenError
from app.core.security import decode_access_token
from app.db import get_session
from app.models import User
from app.repositories import user as user_repo
from app.schemas.enums import UserRole
from app.services.auth_service import AuthService
from app.services.courier_service import CourierService
from app.services.order_service import OrderService


def get_courier_service(session: AsyncSession = Depends(get_session)) -> CourierService:
    """Build a CourierService for the current request."""
    return CourierService(session)


def get_order_service(session: AsyncSession = Depends(get_session)) -> OrderService:
    """Build an OrderService for the current request."""
    return OrderService(session)


def get_auth_service(session: AsyncSession = Depends(get_session)) -> AuthService:
    """Build an AuthService for the current request."""
    return AuthService(session)


def get_redis(request: Request) -> Redis:
    """Return the shared Redis client from application state."""
    return cast(Redis, request.app.state.redis)


def get_broker(request: Request) -> RabbitMQBroker | None:
    """Return the shared RabbitMQ broker, if connected."""
    return cast(RabbitMQBroker | None, request.app.state.broker)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Resolve the authenticated user from the Bearer token."""
    payload = decode_access_token(token)

    subject = payload.get("sub")
    if subject is None:
        raise AuthenticationError("Invalid token")

    try:
        user_id = int(subject)
    except (TypeError, ValueError):
        raise AuthenticationError("Invalid token")

    user = await user_repo.get_by_id(session, user_id)
    if user is None or not user.is_active:
        raise AuthenticationError("User not found or inactive")

    return user


def require_role(
    *roles: UserRole,
) -> Callable[..., Awaitable[User]]:
    """Build a dependency that allows only the given roles."""
    allowed = {role.value for role in roles}

    async def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        """Reject the request unless the role is allowed."""
        if current_user.role not in allowed:
            raise ForbiddenError("Insufficient permissions")
        return current_user

    return role_checker
