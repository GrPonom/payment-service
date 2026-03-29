import hmac
from typing import Annotated

from fastapi import Header

from src.config import settings
from src.utils.exceptions import HTTP_401_UNAUTHORIZED


async def verify_api_key(x_api_key: Annotated[str | None, Header()] = None) -> None:
    if x_api_key is None or not hmac.compare_digest(x_api_key, settings.API_KEY):
        raise HTTP_401_UNAUTHORIZED
