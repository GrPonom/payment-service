from fastapi import APIRouter, Depends

from src.api.http import healthcheck
from src.api.http.v1 import router as v1_router
from src.utils.di import verify_api_key

api_router = APIRouter()

api_router.include_router(
    v1_router,
    prefix='/v1',
    dependencies=[Depends(verify_api_key)],
)
api_router.include_router(healthcheck.router)
