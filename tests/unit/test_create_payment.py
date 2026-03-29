import pytest
from sqlalchemy.exc import IntegrityError

from src.dto.payment import OutboxCreateDTO, PaymentProcessDTO
from src.models.outbox import OutboxEventType
from src.models.payment import Currency
from src.use_cases.create_payment import CreatePaymentUseCase
from tests.factories.payment import PaymentCreateDTOFactory, PaymentOrmFactory


@pytest.fixture
def service(payment_repo, outbox_repo):
    return CreatePaymentUseCase(payment_repo, outbox_repo)


@pytest.mark.parametrize('currency', [Currency.RUB, Currency.USD, Currency.EUR])
async def test_create_payment_all_currencies(service, payment_repo, outbox_repo, currency):
    instance = PaymentOrmFactory.build(currency=currency)
    payment_repo.create.return_value = instance
    dto = PaymentCreateDTOFactory.build(currency=currency)

    result = await service.execute(dto)

    payment_repo.create.assert_called_once()
    outbox_repo.create.assert_called_once()
    payment_repo.session.commit.assert_called_once()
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


async def test_create_payment_idempotency_returns_existing(service, payment_repo, outbox_repo):
    existing = PaymentOrmFactory.build()
    payment_repo.create.side_effect = IntegrityError(None, None, Exception())
    payment_repo.get_by_idempotency_key.return_value = existing
    dto = PaymentCreateDTOFactory.build(idempotency_key=existing.idempotency_key)

    result = await service.execute(dto)

    outbox_repo.create.assert_not_called()
    expected = {
        'id': existing.id,
        'currency': existing.currency,
        'status': existing.status,
        'amount': existing.amount,
        'description': existing.description,
        'metadata': existing.metadata_,
        'idempotency_key': existing.idempotency_key,
        'webhook_url': existing.webhook_url,
        'created_at': existing.created_at,
        'updated_at': existing.updated_at,
        'processed_at': existing.processed_at,
    }
    assert result.model_dump() == expected


async def test_create_payment_creates_outbox_entry(service, payment_repo, outbox_repo):
    instance = PaymentOrmFactory.build()
    payment_repo.create.return_value = instance
    dto = PaymentCreateDTOFactory.build()

    await service.execute(dto)

    outbox_repo.create.assert_called_once()
    call_args = outbox_repo.create.call_args[0][0]
    expected = OutboxCreateDTO(
        payment_id=instance.id,
        event_type=OutboxEventType.PAYMENT_CREATED,
        payload=PaymentProcessDTO(payment_id=instance.id),
    )
    assert call_args == expected
