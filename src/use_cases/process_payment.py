import asyncio
import logging
import random
from datetime import UTC, datetime

import httpx
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.dto.payment import PaymentProcessDTO, WebhookPayloadDTO
from src.models.payment import PaymentStatus
from src.repositories.payment import PaymentRepository
from src.services.webhook import WebhookService

logger = logging.getLogger(__name__)


class ProcessPaymentUseCase:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession], http_client: httpx.AsyncClient) -> None:
        self.session_factory = session_factory
        self.http_client = http_client

    async def execute(self, dto: PaymentProcessDTO) -> None:
        await asyncio.sleep(random.uniform(2, 5))
        status = PaymentStatus.SUCCEEDED if random.random() < 0.9 else PaymentStatus.FAILED

        async with self.session_factory() as session:
            repo = PaymentRepository(session)
            payment = await repo.update_status(
                dto.payment_id,
                status,
                processed_at=datetime.now(UTC),
            )
            await session.commit()

        if payment is None:
            logger.warning('Payment %s already processed, skipping', dto.payment_id)
            return

        if payment.webhook_url:
            sender = WebhookService(self.http_client)
            await sender.execute(
                url=payment.webhook_url,
                payload=WebhookPayloadDTO(
                    payment_id=payment.id,
                    status=payment.status,
                    amount=payment.amount,
                    currency=payment.currency,
                ),
            )
