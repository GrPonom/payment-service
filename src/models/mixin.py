import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as psql
from sqlalchemy.orm import declarative_mixin


@declarative_mixin
class CreateUpdateMixin:
    created_at = sa.Column(
        psql.TIMESTAMP(timezone=True),
        server_default=sa.text('now()'),
        nullable=False,
    )
    updated_at = sa.Column(
        psql.TIMESTAMP(timezone=True),
        server_default=sa.text('now()'),
        onupdate=sa.func.now(),
        nullable=False,
    )
