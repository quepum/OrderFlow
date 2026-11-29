import asyncio
import os
from collections.abc import AsyncIterator

import asyncpg
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.api.deps import get_broker, get_redis
from app.db import get_session
from app.main import app
from app.models import Base

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://orderflow:orderflow@localhost:5432/orderflow_test",
)
_TEST_DB = "orderflow_test"
_ADMIN_URL = TEST_DATABASE_URL.replace(f"/{_TEST_DB}", "/postgres")
_ASYNC_ADMIN_URL = _ADMIN_URL.replace(
    "postgresql+asyncpg://", "postgresql://"
)


def _create_test_database() -> None:
    async def create() -> None:
        connection = await asyncpg.connect(_ASYNC_ADMIN_URL)
        try:
            exists = await connection.fetchval(
                "SELECT 1 FROM pg_database WHERE datname = $1",
                _TEST_DB,
            )
            if not exists:
                await connection.execute(f'CREATE DATABASE "{_TEST_DB}"')
        finally:
            await connection.close()

    asyncio.run(create())


@pytest.fixture(scope="session", autouse=True)
def test_database() -> None:
    _create_test_database()


@pytest_asyncio.fixture
async def engine():
    engine = create_async_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def session(engine) -> AsyncIterator[AsyncSession]:
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session


class FakeRedis:
    def __init__(self, online: bool = True) -> None:
        self.online = online
        self.data: dict[str, str] = {}

    async def get(self, key: str):
        return self.data.get(key)

    async def set(self, key: str, value: str, ex: int | None = None, nx: bool = False):
        if nx and key in self.data:
            return None
        self.data[key] = value
        return True

    async def exists(self, key: str) -> int:
        return 1 if self.online else 0

    async def eval(self, script: str, numkeys: int, key: str, token: str):
        if self.data.get(key) == token:
            self.data.pop(key)
            return 1
        return 0


@pytest.fixture
def fake_redis() -> FakeRedis:
    return FakeRedis()


@pytest_asyncio.fixture
async def client(session, fake_redis) -> AsyncIterator[AsyncClient]:
    async def override_session():
        yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_redis] = lambda: fake_redis
    app.dependency_overrides[get_broker] = lambda: None

    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as http_client:
        yield http_client

    app.dependency_overrides.clear()
