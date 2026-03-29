import asyncio
import logging

from faststream.rabbit import RabbitBroker

from src.config import settings
from src.config.db import factory
from src.config.queues import payments_exchange, payments_queue
from src.repositories.outbox import OutboxRepository

logger = logging.getLogger(__name__)


async def _process_batch(broker: RabbitBroker) -> None:
    async with factory() as session:
        repo = OutboxRepository(session)
        unsent = await repo.get_unsent(settings.OUTBOX_BATCH_SIZE)
        for entry in unsent:
            await broker.publish(
                entry.payload,
                queue=payments_queue,
                exchange=payments_exchange,
            )
            await repo.mark_sent(entry.id)
        await session.commit()


async def main() -> None:
    async with RabbitBroker(settings.rabbitmq_url) as broker:
        await broker.declare_exchange(payments_exchange)
        await broker.declare_queue(payments_queue)
        logger.info('Outbox processor started')
        while True:
            try:
                await _process_batch(broker)
            except Exception as exc:
                logger.error('Outbox processor error: %s', exc)
            await asyncio.sleep(settings.OUTBOX_POLL_INTERVAL)


if __name__ == '__main__':
    asyncio.run(main())
