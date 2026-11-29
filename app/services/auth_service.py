from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.repositories import courier as courier_repo
from app.repositories import user as user_repo
from app.schemas.enums import CourierStatus, UserRole


class AuthService:
    """Registration, login and token issuance."""
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def register(self, email: str, password: str) -> User:
        """Create a courier user, courier profile and commit."""
        user = await user_repo.get_by_email(self.session, email)
        if user:
            raise ConflictError("User with this email already exists")

        created_user = await user_repo.create(
            session=self.session,
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.courier.value,
        )
        await courier_repo.create(
            self.session,
            name=email,
            status=CourierStatus.available.value,
            user_id=created_user.id,
        )
        await self.session.commit()
        await self.session.refresh(created_user)
        return created_user

    async def authenticate(self, email: str, password: str) -> User:
        """Verify credentials and return an active user."""
        user = await user_repo.get_by_email(self.session, email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")
        if not user.is_active:
            raise AuthenticationError("User is inactive")
        return user

    async def create_token(self, user: User) -> str:
        """Issue a JWT for a user."""
        return create_access_token(str(user.id))