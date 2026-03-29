import enum

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as psql

from src.models.base import Base


class OutboxEventType(enum.StrEnum):
    PAYMENT_CREATED = 'payment.created'


class Outbox(Base):
    payment_id = sa.Column(
        psql.UUID(as_uuid=True),
        sa.ForeignKey('payment.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    event_type = sa.Column(sa.String(100), nullable=False)
    payload = sa.Column(psql.JSONB, nullable=False)
    is_sent = sa.Column(sa.Boolean, nullable=False, default=False, server_default='false')
    created_at = sa.Column(
        psql.TIMESTAMP(timezone=True),
        server_default=sa.text('now()'),
        nullable=False,
    )
    sent_at = sa.Column(psql.TIMESTAMP(timezone=True), nullable=True)
