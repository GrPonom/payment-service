from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest


@pytest.fixture
def payment_repo() -> AsyncMock:
    repo = AsyncMock()
    repo.session = AsyncMock()
    repo.session.commit = AsyncMock()
    return repo


@pytest.fixture
def outbox_repo() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def http_client() -> AsyncMock:
    return AsyncMock(spec=httpx.AsyncClient)


@pytest.fixture
def process_session_factory():
    def _make(payment_instance):
        session = AsyncMock()
        session.commit = AsyncMock()
        repo_mock = AsyncMock()
        repo_mock.get_by_id.return_value = payment_instance
        repo_mock.update_status.return_value = payment_instance

        session_factory = MagicMock()
        session_ctx = AsyncMock()
        session_ctx.__aenter__ = AsyncMock(return_value=session)
        session_ctx.__aexit__ = AsyncMock(return_value=False)
        session_factory.return_value = session_ctx
        return session_factory, repo_mock

    return _make


@pytest.fixture
def outbox_session_factory():
    def _make(unsent_entries):
        session = AsyncMock()
        session.commit = AsyncMock()
        repo_mock = AsyncMock()
        repo_mock.get_unsent.return_value = unsent_entries
        repo_mock.mark_sent = AsyncMock()

        session_factory = MagicMock()
        session_ctx = AsyncMock()
        session_ctx.__aenter__ = AsyncMock(return_value=session)
        session_ctx.__aexit__ = AsyncMock(return_value=False)
        session_factory.return_value = session_ctx
        return session_factory, repo_mock

    return _make
