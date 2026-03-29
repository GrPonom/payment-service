from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter()


@router.get('/healthcheck', tags=['System'])
async def healthcheck() -> JSONResponse:
    return JSONResponse(content={'status': 'ok'})
