from fastapi import APIRouter, status, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.courier import CourierCreate, CourierRead
from app.repositories import courier as repo
router = APIRouter(prefix="/couriers", tags=["couriers"])

@router.post("", response_model=CourierRead, status_code=status.HTTP_201_CREATED)
async def create(courier_data: CourierCreate, session: AsyncSession = Depends(get_session)) -> CourierRead:
    courier = await repo.create(
        session=session,
        name=courier_data.name,
        status=courier_data.status)
    await session.commit()
    await session.refresh(courier)
    return CourierRead.model_validate(courier)

@router.get("", response_model=list[CourierRead])
async def get_all(session: AsyncSession = Depends(get_session)) -> list[CourierRead]:
    couriers_lst = await repo.get_all(session)
    return [CourierRead.model_validate(c) for c in couriers_lst]

@router.get("/{courier_id}", response_model=CourierRead)
async def get_by_id(courier_id: int, session: AsyncSession = Depends(get_session)) -> CourierRead:
    courier = await repo.get_by_id(session=session, courier_id=courier_id)
    if courier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return CourierRead.model_validate(courier)