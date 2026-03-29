from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import AnyHttpUrl, BaseModel, field_validator

from src.api.http.schemas.base import BaseSchema
from src.dto.payment import PaymentReadDTO
from src.models.payment import Currency, PaymentStatus


class PaymentCreateRequest(BaseModel):
    amount: Decimal
    currency: Currency
    description: str | None = None
    metadata: dict | None = None
    webhook_url: AnyHttpUrl | None = None

    @field_validator('amount')
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            msg = 'Amount must be positive'
            raise ValueError(msg)
        return v


class PaymentResponse(BaseSchema[PaymentReadDTO]):
    id: UUID
    amount: Decimal
    currency: Currency
    description: str | None
    metadata: dict | None
    status: PaymentStatus
    idempotency_key: str
    webhook_url: str | None
    created_at: datetime
    updated_at: datetime
    processed_at: datetime | None
