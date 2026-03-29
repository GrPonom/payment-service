from datetime import datetime
from uuid import UUID

import sqlalchemy as sa

from src.dto.payment import PaymentCreateDTO
from src.models.payment import Payment, PaymentStatus
from src.repositories.base import BaseRepository


class PaymentRepository(BaseRepository):
    model = Payment

    async def get_by_id(self, payment_id: UUID) -> Payment | None:
        result = await self.session.execute(sa.select(self.model).where(self.model.id == payment_id))
        return result.scalar_one_or_none()

    async def get_by_idempotency_key(self, key: str) -> Payment | None:
        result = await self.session.execute(sa.select(self.model).where(self.model.idempotency_key == key))
        return result.scalar_one_or_none()

    async def create(self, dto: PaymentCreateDTO) -> Payment:
        instance = self.model(
            amount=dto.amount,
            currency=dto.currency,
            description=dto.description,
            metadata_=dto.metadata,
            idempotency_key=dto.idempotency_key,
            webhook_url=dto.webhook_url,
        )
        self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def update_status(
        self,
        payment_id: UUID,
        status: PaymentStatus,
        processed_at: datetime | None = None,
    ) -> Payment | None:
        stmt = (
            sa.update(self.model)
            .where(self.model.id == payment_id, self.model.status == PaymentStatus.PENDING)
            .values(status=status, processed_at=processed_at)
            .returning(self.model)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
