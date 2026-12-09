"""Pydantic v1 / v2 compatibility helpers so rsi-skills runs cleanly on Pydantic 1.10+ and 2.x."""

from __future__ import annotations

import json
from typing import Any, Type, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

PYDANTIC_V2 = hasattr(BaseModel, "model_dump")


def to_dict(model: BaseModel) -> dict[str, Any]:
    if PYDANTIC_V2:
        return model.model_dump()  # type: ignore[attr-defined]
    return model.dict()


def to_json(model: BaseModel, *, indent: int | None = None) -> str:
    if PYDANTIC_V2:
        return model.model_dump_json(indent=indent)  # type: ignore[attr-defined]
    return json.dumps(model.dict(), indent=indent, default=str)


def from_dict(cls: Type[T], data: dict[str, Any]) -> T:
    if PYDANTIC_V2:
        return cls.model_validate(data)  # type: ignore[attr-defined]
    return cls.parse_obj(data)


def from_json(cls: Type[T], raw: str) -> T:
    if PYDANTIC_V2:
        return cls.model_validate_json(raw)  # type: ignore[attr-defined]
    return cls.parse_raw(raw)


def copy_model(model: T, *, deep: bool = True) -> T:
    if PYDANTIC_V2:
        return model.model_copy(deep=deep)  # type: ignore[attr-defined]
    return model.copy(deep=deep)


def json_schema_of(cls: Type[BaseModel]) -> dict[str, Any]:
    if PYDANTIC_V2:
        return cls.model_json_schema()  # type: ignore[attr-defined]
    return cls.schema()
