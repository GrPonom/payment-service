from faststream.rabbit import RabbitExchange, RabbitQueue
from faststream.rabbit.schemas import ExchangeType

from src.config import settings

payments_exchange = RabbitExchange(
    settings.PAYMENTS_EXCHANGE,
    type=ExchangeType.DIRECT,
    durable=True,
)

payments_queue = RabbitQueue(
    settings.PAYMENTS_QUEUE,
    durable=True,
    routing_key=settings.PAYMENTS_QUEUE,
    arguments={
        'x-queue-type': 'quorum',
        'x-dead-letter-exchange': '',
        'x-dead-letter-routing-key': settings.PAYMENTS_DLQ,
        'x-delivery-limit': settings.PAYMENTS_CONSUMER_RETRIES,
    },
)
