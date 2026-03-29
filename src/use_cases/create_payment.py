from typing import Annotated

from fastapi import Depends
from sqlalchemy.exc import IntegrityError

from src.dto.payment import OutboxCreateDTO, PaymentCreateDTO, PaymentProcessDTO, PaymentReadDTO
from src.models.outbox import OutboxEventType
from src.repositories.outbox import OutboxRepository
from src.repositories.payment import PaymentRepository


class CreatePaymentUseCase:
    def __init__(
        self,
        payment_repo: Annotated[PaymentRepository, Depends()],
        outbox_repo: Annotated[OutboxRepository, Depends()],
    ) -> None:
        self.payment_repo = payment_repo
        self.outbox_repo = outbox_repo

    async def execute(self, dto: PaymentCreateDTO) -> PaymentReadDTO:
        try:
            payment = await self.payment_repo.create(dto)
            await self.outbox_repo.create(
                OutboxCreateDTO(
                    payment_id=payment.id,
                    event_type=OutboxEventType.PAYMENT_CREATED,
                    payload=PaymentProcessDTO(payment_id=payment.id),
                )
            )
            await self.payment_repo.session.commit()
        except IntegrityError:
            await self.payment_repo.session.rollback()
            existing = await self.payment_repo.get_by_idempotency_key(dto.idempotency_key)
            return PaymentReadDTO.model_validate(existing)
        return PaymentReadDTO.model_validate(payment)
