from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import Field

from src.dto.base import BaseDTO
from src.models.outbox import OutboxEventType
from src.models.payment import Currency, PaymentStatus


class PaymentCreateDTO(BaseDTO):
    amount: Decimal
    currency: Currency
    description: str | None = None
    metadata: dict | None = None
    idempotency_key: str
    webhook_url: str | None = None


class PaymentReadDTO(BaseDTO):
    id: UUID
    amount: Decimal
    currency: Currency
    description: str | None
    metadata: dict | None = Field(None, validation_alias='metadata_')
    status: PaymentStatus
    idempotency_key: str
    webhook_url: str | None
    created_at: datetime
    updated_at: datetime
    processed_at: datetime | None

    model_config = {'from_attributes': True, 'populate_by_name': True}


class PaymentProcessDTO(BaseDTO):
    payment_id: UUID


class WebhookPayloadDTO(BaseDTO):
    payment_id: UUID
    status: PaymentStatus
    amount: Decimal
    currency: Currency


class OutboxCreateDTO(BaseDTO):
    payment_id: UUID
    event_type: OutboxEventType
    payload: PaymentProcessDTO
