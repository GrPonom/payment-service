import enum

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as psql

from src.models.base import Base
from src.models.mixin import CreateUpdateMixin


class PaymentStatus(enum.StrEnum):
    PENDING = 'pending'
    SUCCEEDED = 'succeeded'
    FAILED = 'failed'


class Currency(enum.StrEnum):
    RUB = 'RUB'
    USD = 'USD'
    EUR = 'EUR'


class Payment(CreateUpdateMixin, Base):
    amount = sa.Column(sa.Numeric(precision=12, scale=2), nullable=False)
    currency = sa.Column(
        sa.Enum(Currency, name='currency_type', values_callable=lambda x: [e.value for e in x]),
        nullable=False,
    )
    description = sa.Column(sa.String(500), nullable=True)
    metadata_ = sa.Column('metadata', psql.JSONB, nullable=True, default=dict)
    status = sa.Column(
        sa.Enum(PaymentStatus, name='payment_status', values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        default=PaymentStatus.PENDING,
        server_default='pending',
    )
    idempotency_key = sa.Column(sa.String(255), nullable=False, unique=True, index=True)
    webhook_url = sa.Column(sa.String(2048), nullable=True)
    processed_at = sa.Column(psql.TIMESTAMP(timezone=True), nullable=True)
