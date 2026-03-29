from abc import ABC
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

from src.config.db import get_session


class BaseRepository(ABC):
    model: type[DeclarativeBase]

    def __init__(self, session: Annotated[AsyncSession, Depends(get_session)]) -> None:
        self.session = session
