from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from src.dto.payment import PaymentProcessDTO
from src.models.payment import PaymentStatus
from src.use_cases.process_payment import ProcessPaymentUseCase
from tests.factories.payment import PaymentOrmFactory


@pytest.mark.parametrize(
    'random_val,expected_status',
    [
        (0.89, PaymentStatus.SUCCEEDED),
        (0.91, PaymentStatus.FAILED),
    ],
)
async def test_process_payment_status(http_client, process_session_factory, random_val, expected_status):
    payment = PaymentOrmFactory.build(status=expected_status)
    session_factory, repo_mock = process_session_factory(payment)
    repo_mock.update_status.return_value = payment
    service = ProcessPaymentUseCase(session_factory, http_client)
    dto = PaymentProcessDTO(payment_id=uuid4())

    with (
        patch('src.use_cases.process_payment.PaymentRepository', return_value=repo_mock),
        patch('asyncio.sleep', new_callable=AsyncMock),
        patch('random.random', return_value=random_val),
    ):
        await service.execute(dto)

    repo_mock.update_status.assert_called_once()
    assert repo_mock.update_status.call_args[0][1] == expected_status


async def test_process_payment_sends_webhook_when_url_set(http_client, process_session_factory):
    payment = PaymentOrmFactory.build(webhook_url='http://example.com/webhook')
    session_factory, repo_mock = process_session_factory(payment)
    repo_mock.update_status.return_value = payment
    http_client.post.return_value = MagicMock(status_code=200)
    service = ProcessPaymentUseCase(session_factory, http_client)
    dto = PaymentProcessDTO(payment_id=uuid4())

    with (
        patch('src.use_cases.process_payment.PaymentRepository', return_value=repo_mock),
        patch('asyncio.sleep', new_callable=AsyncMock),
    ):
        await service.execute(dto)

    http_client.post.assert_called_once()


async def test_process_payment_no_webhook_when_url_not_set(http_client, process_session_factory):
    payment = PaymentOrmFactory.build(webhook_url=None)
    session_factory, repo_mock = process_session_factory(payment)
    repo_mock.update_status.return_value = payment
    service = ProcessPaymentUseCase(session_factory, http_client)
    dto = PaymentProcessDTO(payment_id=uuid4())

    with (
        patch('src.use_cases.process_payment.PaymentRepository', return_value=repo_mock),
        patch('asyncio.sleep', new_callable=AsyncMock),
    ):
        await service.execute(dto)

    http_client.post.assert_not_called()


async def test_process_payment_skips_already_processed(http_client, process_session_factory):
    payment = PaymentOrmFactory.build(webhook_url='http://example.com/webhook')
    session_factory, repo_mock = process_session_factory(payment)
    repo_mock.update_status.return_value = None
    service = ProcessPaymentUseCase(session_factory, http_client)
    dto = PaymentProcessDTO(payment_id=uuid4())

    with (
        patch('src.use_cases.process_payment.PaymentRepository', return_value=repo_mock),
        patch('asyncio.sleep', new_callable=AsyncMock),
    ):
        await service.execute(dto)

    http_client.post.assert_not_called()
