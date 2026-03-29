from fastapi import FastAPI

from src.api.http.router import api_router
from src.config import settings

app = FastAPI(
    title=settings.NAME,
    description=settings.DESCRIPTION,
    version=settings.VERSION,
    openapi_url=f'{settings.DOCS}/openapi.json',
)

app.include_router(api_router, prefix=settings.API)
