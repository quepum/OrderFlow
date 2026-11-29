from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, AuthenticationError
from app.models import User
from app.repositories import user as user_repo
from app.core.security import verify_password, hash_password, create_access_token
from app.schemas.enums import UserRole


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def register(self, email: str, password: str) -> User:
        user = await user_repo.get_by_email(self.session, email)
        if user:
            raise ConflictError("User with this email already exists")

        created_user = await user_repo.create(session=self.session, email=email, hashed_password=hash_password(password), role=UserRole.courier.value)
        await self.session.commit()
        await self.session.refresh(created_user)
        return created_user

    async def authenticate(self, email: str, password: str) -> User:
        user = await user_repo.get_by_email(self.session, email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")
        if not user.is_active:
            raise AuthenticationError("User is inactive")
        return user

    async def create_token(self, user: User) -> str:
        return create_access_token(str(user.id))