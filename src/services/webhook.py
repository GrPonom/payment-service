import asyncio
import logging

import httpx

from src.config import settings
from src.dto.payment import WebhookPayloadDTO

logger = logging.getLogger(__name__)


class WebhookService:
    def __init__(self, http_client: httpx.AsyncClient) -> None:
        self.http_client = http_client

    async def execute(self, url: str, payload: WebhookPayloadDTO) -> None:
        for attempt in range(settings.WEBHOOK_MAX_RETRIES):
            try:
                response = await self.http_client.post(url, json=payload.model_dump(mode='json'), timeout=10.0)
                if response.status_code < 400:
                    return
            except Exception as exc:
                logger.warning('Webhook attempt %d failed: %s', attempt + 1, exc)

            if attempt < settings.WEBHOOK_MAX_RETRIES - 1:
                await asyncio.sleep(settings.WEBHOOK_BASE_DELAY * (2**attempt))

        logger.error('Webhook delivery failed after %d attempts: %s', settings.WEBHOOK_MAX_RETRIES, url)
