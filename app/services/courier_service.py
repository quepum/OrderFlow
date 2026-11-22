from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Courier
from app.repositories import courier as courier_repo
from app.core.exceptions import NotFoundError


class CourierService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, name: str, status: str) -> Courier:
        courier = await courier_repo.create(session=self.session, name=name, status=status)
        await self.session.commit()
        await self.session.refresh(courier)
        return courier

    async def get_by_id(self, id: int) -> Courier:
        courier = await courier_repo.get_by_id(self.session, id)
        if courier is None:
            raise NotFoundError("Courier not found")
        return courier

    async def get_all(self) -> list[Courier]:
        return await courier_repo.get_all(self.session)