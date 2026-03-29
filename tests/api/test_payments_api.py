from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import HTTPException
from httpx import AsyncClient

from src.models.payment import Currency, PaymentStatus
from tests.factories.payment import PaymentReadDTOFactory


@pytest.mark.parametrize('currency', ['RUB', 'USD', 'EUR'])
async def test_create_payment_returns_202(client: AsyncClient, currency: str):
    idempotency_key = str(uuid4())
    dto = PaymentReadDTOFactory.build(currency=Currency(currency), idempotency_key=idempotency_key)

    with patch('src.use_cases.create_payment.CreatePaymentUseCase.execute', new_callable=AsyncMock) as mock_execute:
        mock_execute.return_value = dto

        response = await client.post(
            '/api/v1/payments',
            json={'amount': '100.00', 'currency': currency},
            headers={'X-API-Key': 'test-api-key', 'Idempotency-Key': idempotency_key},
        )

    assert response.status_code == 202
    assert response.json() == dto.model_dump(mode='json')


async def test_create_payment_without_api_key_returns_401(client: AsyncClient):
    idempotency_key = str(uuid4())

    response = await client.post(
        '/api/v1/payments',
        json={'amount': '100.00', 'currency': 'RUB'},
        headers={'Idempotency-Key': idempotency_key},
    )

    assert response.status_code == 401


async def test_create_payment_wrong_api_key_returns_401(client: AsyncClient):
    idempotency_key = str(uuid4())

    response = await client.post(
        '/api/v1/payments',
        json={'amount': '100.00', 'currency': 'RUB'},
        headers={'X-API-Key': 'wrong-key', 'Idempotency-Key': idempotency_key},
    )

    assert response.status_code == 401


async def test_create_payment_without_idempotency_key_returns_422(client: AsyncClient):
    response = await client.post(
        '/api/v1/payments',
        json={'amount': '100.00', 'currency': 'RUB'},
        headers={'X-API-Key': 'test-api-key'},
    )

    assert response.status_code == 422


async def test_create_payment_negative_amount_returns_422(client: AsyncClient):
    response = await client.post(
        '/api/v1/payments',
        json={'amount': '-10.00', 'currency': 'RUB'},
        headers={'X-API-Key': 'test-api-key', 'Idempotency-Key': str(uuid4())},
    )

    assert response.status_code == 422


async def test_create_payment_idempotency_returns_same_payment(client: AsyncClient):
    idempotency_key = str(uuid4())
    existing = PaymentReadDTOFactory.build(idempotency_key=idempotency_key)

    with patch('src.use_cases.create_payment.CreatePaymentUseCase.execute', new_callable=AsyncMock) as mock_execute:
        mock_execute.return_value = existing

        response1 = await client.post(
            '/api/v1/payments',
            json={'amount': '100.00', 'currency': 'RUB'},
            headers={'X-API-Key': 'test-api-key', 'Idempotency-Key': idempotency_key},
        )
        response2 = await client.post(
            '/api/v1/payments',
            json={'amount': '100.00', 'currency': 'RUB'},
            headers={'X-API-Key': 'test-api-key', 'Idempotency-Key': idempotency_key},
        )

    assert response1.status_code == 202
    assert response2.status_code == 202
    assert response1.json() == response2.json()


async def test_get_payment_found(client: AsyncClient):
    payment_id = uuid4()
    dto = PaymentReadDTOFactory.build(id=payment_id)

    with patch('src.use_cases.get_payment.GetPaymentUseCase.execute', new_callable=AsyncMock) as mock_execute:
        mock_execute.return_value = dto

        response = await client.get(
            f'/api/v1/payments/{payment_id}',
            headers={'X-API-Key': 'test-api-key'},
        )

    assert response.status_code == 200
    assert response.json() == dto.model_dump(mode='json')


async def test_get_payment_not_found(client: AsyncClient):
    payment_id = uuid4()

    with patch('src.use_cases.get_payment.GetPaymentUseCase.execute', new_callable=AsyncMock) as mock_execute:
        mock_execute.side_effect = HTTPException(status_code=404, detail='Not Found')

        response = await client.get(
            f'/api/v1/payments/{payment_id}',
            headers={'X-API-Key': 'test-api-key'},
        )

    assert response.status_code == 404


@pytest.mark.parametrize('status', ['pending', 'succeeded', 'failed'])
async def test_get_payment_returns_correct_status(client: AsyncClient, status: str):
    payment_id = uuid4()
    dto = PaymentReadDTOFactory.build(id=payment_id, status=PaymentStatus(status))

    with patch('src.use_cases.get_payment.GetPaymentUseCase.execute', new_callable=AsyncMock) as mock_execute:
        mock_execute.return_value = dto

        response = await client.get(
            f'/api/v1/payments/{payment_id}',
            headers={'X-API-Key': 'test-api-key'},
        )

    assert response.status_code == 200
    assert response.json() == dto.model_dump(mode='json')


async def test_healthcheck(client: AsyncClient):
    response = await client.get('/api/healthcheck')

    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}
