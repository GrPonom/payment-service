from typing import Any, Self

from pydantic import BaseModel


class BaseDTO(BaseModel):
    @classmethod
    def from_schema(cls, schema: BaseModel, **kwargs: Any) -> Self:
        return cls(**schema.model_dump(), **kwargs)
