from typing import Self, TypeVar

from pydantic import BaseModel

from src.dto.base import BaseDTO

DTO = TypeVar('DTO', bound=BaseDTO)


class BaseSchema[DTO: BaseDTO](BaseModel):
    @classmethod
    def from_dto(cls, dto: DTO) -> Self:
        return cls(**dto.model_dump())
