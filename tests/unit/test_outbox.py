from unittest.mock import AsyncMock, patch

import pytest

from src.app.outbox import _process_batch
from tests.factories.payment import OutboxEntryFactory


@pytest.mark.parametrize('entry_count', [0, 1, 3])
async def test_outbox_publishes_unsent(outbox_session_factory, entry_count):
    entries = OutboxEntryFactory.batch(entry_count)
    session_factory, repo_mock = outbox_session_factory(entries)
    broker = AsyncMock()

    with (
        patch('src.app.outbox.factory', session_factory),
        patch('src.app.outbox.OutboxRepository', return_value=repo_mock),
    ):
        await _process_batch(broker)

    assert broker.publish.call_count == entry_count
    assert repo_mock.mark_sent.call_count == entry_count


async def test_outbox_marks_sent_after_publish(outbox_session_factory):
    entry = OutboxEntryFactory.build()
    session_factory, repo_mock = outbox_session_factory([entry])
    broker = AsyncMock()

    with (
        patch('src.app.outbox.factory', session_factory),
        patch('src.app.outbox.OutboxRepository', return_value=repo_mock),
    ):
        await _process_batch(broker)

    repo_mock.mark_sent.assert_called_once_with(entry.id)
