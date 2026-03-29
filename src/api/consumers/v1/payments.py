from faststream.middlewares import AckPolicy

import src.services.state as state
from src.api.consumers.router import broker
from src.config.queues import payments_exchange, payments_queue
from src.dto.payment import PaymentProcessDTO


@broker.subscriber(payments_queue, payments_exchange, ack_policy=AckPolicy.NACK_ON_ERROR)
async def handle_payment(payload: PaymentProcessDTO) -> None:
    await state.process_service.execute(payload)
