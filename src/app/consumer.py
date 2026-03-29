from contextlib import asynccontextmanager

import httpx
from faststream import FastStream

import src.api.consumers.v1.payments  # noqa: F401 — registers subscriber
import src.services.state as state
from src.api.consumers.router import broker
from src.config.db import factory
from src.use_cases.process_payment import ProcessPaymentUseCase


@asynccontextmanager
async def lifespan():
    http_client = httpx.AsyncClient()
    state.process_service = ProcessPaymentUseCase(factory, http_client)
    try:
        yield
    finally:
        await http_client.aclose()


app = FastStream(broker, lifespan=lifespan)
