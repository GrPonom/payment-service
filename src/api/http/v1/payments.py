from uuid import UUID

from fastapi import APIRouter, Depends, Header, status

from src.api.http.schemas.payment import PaymentCreateRequest, PaymentResponse
from src.dto.payment import PaymentCreateDTO
from src.use_cases.create_payment import CreatePaymentUseCase
from src.use_cases.get_payment import GetPaymentUseCase

router = APIRouter(prefix='/payments', tags=['Payments'])


@router.post('', status_code=status.HTTP_202_ACCEPTED)
async def create_payment(
    body: PaymentCreateRequest,
    idempotency_key: str = Header(alias='Idempotency-Key'),
    service: CreatePaymentUseCase = Depends(),
) -> PaymentResponse:
    dto = PaymentCreateDTO.from_schema(body, idempotency_key=idempotency_key)
    result = await service.execute(dto)
    return PaymentResponse.from_dto(result)


@router.get('/{payment_id}')
async def get_payment(
    payment_id: UUID,
    service: GetPaymentUseCase = Depends(),
) -> PaymentResponse:
    result = await service.execute(payment_id)
    return PaymentResponse.from_dto(result)
