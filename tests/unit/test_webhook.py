from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from src.services.webhook import WebhookService
from tests.factories.payment import WebhookPayloadDTOFactory


@pytest.fixture
def service(http_client):
    return WebhookService(http_client)


@pytest.fixture
def payload():
    return WebhookPayloadDTOFactory.build()


def make_response(status_code: int) -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    return resp


@pytest.mark.parametrize('status_code', [200, 201, 204])
async def test_webhook_success_on_first_attempt(service, http_client, payload, status_code):
    http_client.post.return_value = make_response(status_code)

    await service.execute('http://example.com/webhook', payload)

    http_client.post.assert_called_once()


@pytest.mark.parametrize('fail_count,expected_calls', [(1, 2), (2, 3)])
async def test_webhook_retries_on_failure(service, http_client, payload, fail_count, expected_calls):
    http_client.post.side_effect = [make_response(500)] * fail_count + [make_response(200)]

    with patch('asyncio.sleep', new_callable=AsyncMock):
        await service.execute('http://example.com/webhook', payload)

    assert http_client.post.call_count == expected_calls


async def test_webhook_exhausts_all_retries(service, http_client, payload):
    http_client.post.side_effect = httpx.ConnectError('Connection refused')

    with patch('asyncio.sleep', new_callable=AsyncMock):
        await service.execute('http://example.com/webhook', payload)

    assert http_client.post.call_count == 3
