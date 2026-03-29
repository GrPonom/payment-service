from datetime import UTC, datetime
from uuid import UUID

import sqlalchemy as sa

from src.dto.payment import OutboxCreateDTO
from src.models.outbox import Outbox
from src.repositories.base import BaseRepository


class OutboxRepository(BaseRepository):
    model = Outbox

    async def create(self, dto: OutboxCreateDTO) -> Outbox:
        instance = self.model(
            payment_id=dto.payment_id,
            event_type=dto.event_type,
            payload=dto.payload.model_dump(mode='json'),
        )
        self.session.add(instance)
        await self.session.flush()
        return instance

    async def get_unsent(self, limit: int) -> list[Outbox]:
        result = await self.session.execute(
            sa.select(self.model)
            .where(self.model.is_sent.is_(False))
            .order_by(self.model.created_at.asc())
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
        return list(result.scalars().all())

    async def mark_sent(self, outbox_id: UUID) -> None:
        instance = await self.session.get(self.model, outbox_id)
        instance.is_sent = True
        instance.sent_at = datetime.now(UTC)
        await self.session.flush()
