from pydantic import EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


async def get_by_email(session: AsyncSession, email: EmailStr) -> User | None:
    """Return a user by exact email."""
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()
async def get_by_id(session: AsyncSession, user_id: int) -> User | None:
    """Return a user by primary key."""
    return await session.get(User, user_id)

async def create(session: AsyncSession, email: EmailStr, hashed_password: str, role: str) -> User:
    """Insert a user with an already-hashed password."""
    user = User(email=email, hashed_password=hashed_password, role=role)
    session.add(user)
    await session.flush()
    return user