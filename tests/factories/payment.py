from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory
from polyfactory.fields import Use

from src.dto.payment import OutboxCreateDTO, PaymentCreateDTO, PaymentReadDTO, WebhookPayloadDTO
from src.models.outbox import Outbox
from src.models.payment import Currency, Payment, PaymentStatus


class PaymentCreateDTOFactory(ModelFactory):
    __model__ = PaymentCreateDTO

    amount = Decimal('100.00')
    currency = Currency.RUB
    idempotency_key = Use(lambda: str(uuid4()))


class PaymentReadDTOFactory(ModelFactory):
    __model__ = PaymentReadDTO

    id = Use(uuid4)
    amount = Decimal('100.00')
    currency = Currency.RUB
    description = None
    metadata = None
    status = PaymentStatus.PENDING
    idempotency_key = Use(lambda: str(uuid4()))
    webhook_url = None
    created_at = Use(lambda: datetime.now(UTC))
    updated_at = Use(lambda: datetime.now(UTC))
    processed_at = None


class PaymentOrmFactory(SQLAlchemyFactory):
    __model__ = Payment
    __set_relationships__ = False

    amount = Decimal('100.00')
    currency = Currency.RUB
    status = PaymentStatus.PENDING
    description = None
    metadata_ = None
    webhook_url = None
    processed_at = None
    idempotency_key = Use(lambda: str(uuid4()))
    created_at = Use(lambda: datetime.now(UTC))
    updated_at = Use(lambda: datetime.now(UTC))


class OutboxEntryFactory(SQLAlchemyFactory):
    __model__ = Outbox
    __set_relationships__ = False

    event_type = 'payment.created'
    is_sent = False
    sent_at = None
    payment_id = Use(uuid4)
    payload = Use(lambda: {'payment_id': str(uuid4())})


class OutboxCreateDTOFactory(ModelFactory):
    __model__ = OutboxCreateDTO

    event_type = 'payment.created'
    payment_id = Use(uuid4)
    payload = Use(lambda: {'payment_id': str(uuid4())})


class WebhookPayloadDTOFactory(ModelFactory):
    __model__ = WebhookPayloadDTO

    payment_id = Use(uuid4)
    status = PaymentStatus.SUCCEEDED
    amount = Decimal('100.00')
    currency = Currency.RUB
