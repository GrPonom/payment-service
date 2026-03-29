from typing import Annotated
from uuid import UUID

from fastapi import Depends

from src.dto.payment import PaymentReadDTO
from src.repositories.payment import PaymentRepository
from src.utils.exceptions import HTTP_404_NOT_FOUND


class GetPaymentUseCase:
    def __init__(self, payment_repo: Annotated[PaymentRepository, Depends()]) -> None:
        self.payment_repo = payment_repo

    async def execute(self, payment_id: UUID) -> PaymentReadDTO:
        payment = await self.payment_repo.get_by_id(payment_id)
        if payment is None:
            raise HTTP_404_NOT_FOUND
        return PaymentReadDTO.model_validate(payment)
