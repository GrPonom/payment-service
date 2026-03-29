from uuid import uuid4

import pytest
from fastapi import HTTPException

from src.use_cases.get_payment import GetPaymentUseCase
from tests.factories.payment import PaymentOrmFactory


@pytest.fixture
def service(payment_repo):
    return GetPaymentUseCase(payment_repo)


async def test_get_payment_found(service, payment_repo):
    instance = PaymentOrmFactory.build()
    payment_repo.get_by_id.return_value = instance

    result = await service.execute(instance.id)

    payment_repo.get_by_id.assert_called_once_with(instance.id)
    expected = {
        'id': instance.id,
        'currency': instance.currency,
        'status': instance.status,
        'amount': instance.amount,
        'description': instance.description,
        'metadata': instance.metadata_,
        'idempotency_key': instance.idempotency_key,
        'webhook_url': instance.webhook_url,
        'created_at': instance.created_at,
        'updated_at': instance.updated_at,
        'processed_at': instance.processed_at,
    }
    assert result.model_dump() == expected


async def test_get_payment_not_found(service, payment_repo):
    payment_repo.get_by_id.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        await service.execute(uuid4())

    assert exc_info.value.status_code == 404
