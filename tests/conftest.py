import os

import pytest_asyncio
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough-for-tests")
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/app")
os.environ.setdefault("TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from app.core.config import get_settings
from app.db import Base, create_engine, get_db
from app.main import app


def _database_identity(database_url: str) -> tuple:
    url = make_url(database_url)
    return (
        url.get_backend_name(),
        url.host,
        url.port,
        url.username,
        url.database,
        tuple(sorted(url.query.items())),
    )


@pytest_asyncio.fixture(scope="session")
async def test_engine() -> AsyncEngine:
    settings = get_settings()
    if _database_identity(settings.database_url) == _database_identity(settings.test_database_url):
        raise RuntimeError("TEST_DATABASE_URL must be different from DATABASE_URL")

    engine = create_engine(settings.test_database_url)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(autouse=True)
async def isolated_database(test_engine: AsyncEngine):
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)

    test_session_factory = async_sessionmaker(test_engine, expire_on_commit=False)

    async def override_get_db():
        async with test_session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.pop(get_db, None)

    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
