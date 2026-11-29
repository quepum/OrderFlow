import pytest

from app.core.security import create_access_token, hash_password
from app.repositories import user as user_repo
from app.schemas.enums import UserRole


@pytest.mark.asyncio
async def test_health(client) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_me_requires_token(client) -> None:
    response = await client.get("/users/me")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_courier_cannot_create_order(client, session) -> None:
    courier_user = await user_repo.create(
        session,
        email="courier@example.com",
        hashed_password=hash_password("password123"),
        role=UserRole.courier.value,
    )
    await session.commit()
    token = create_access_token(str(courier_user.id))

    response = await client.post(
        "/orders",
        json={"title": "Should fail"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_manager_can_create_order(client, session) -> None:
    manager = await user_repo.create(
        session,
        email="manager@example.com",
        hashed_password=hash_password("password123"),
        role=UserRole.manager.value,
    )
    await session.commit()
    token = create_access_token(str(manager.id))

    response = await client.post(
        "/orders",
        json={"title": "Manager order"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    assert response.json()["status"] == "created"
