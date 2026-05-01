from unittest.mock import AsyncMock,patch
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.main import app
from app.database import Base, get_db, engine, async_session



@pytest.fixture(autouse=True)
def mock_redis():
    m_get = AsyncMock()
    m_set = AsyncMock()

    with patch("app.redis_client.redis_client.get", new=m_get), \
         patch("app.redis_client.redis_client.set", new=m_set):

        m_get.return_value = None
        yield m_get, m_set


@pytest_asyncio.fixture(scope="session", autouse=True)
async def create_test_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncSession:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.rollback()


@pytest_asyncio.fixture
async def test_app(db_session: AsyncSession):
    async def _get_db_override():
        return db_session

    app.dependency_overrides[get_db] = _get_db_override
    try:
        yield app
    finally:
        app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client(test_app):
    async with AsyncClient(base_url="http://localhost:8000",transport=ASGITransport(test_app)) as c:
        yield c
