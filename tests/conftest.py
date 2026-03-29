from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient

from src.app.fastapi import app
from src.config.db import get_session
from src.config.settings import Settings


@pytest.fixture
def mock_session() -> AsyncMock:
    session = AsyncMock()
    session.commit = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.get = AsyncMock()
    session.execute = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def override_session(mock_session: AsyncMock):
    async def _override() -> AsyncGenerator:
        yield mock_session

    app.dependency_overrides[get_session] = _override
    yield
    app.dependency_overrides.clear()


@pytest.fixture
async def client(override_session) -> AsyncGenerator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as ac:
        yield ac


@pytest.fixture
def api_key() -> str:
    return 'test-api-key'


@pytest.fixture(autouse=True)
def patch_settings(monkeypatch):
    monkeypatch.setattr('src.config.settings.API_KEY', 'test-api-key')
    monkeypatch.setattr(
        'src.utils.di.auth.settings',
        Settings.model_construct(
            API_KEY='test-api-key',
            DB_USERNAME='test',
            DB_PASSWORD='test',
            DB_HOST='localhost',
            DB_PORT=5432,
            DB_NAME='test',
        ),
    )
