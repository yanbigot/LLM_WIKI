from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ValidationError


class BaseValidator:
    def __init__(self, schema_model: type[BaseModel]) -> None:
        self.schema_model = schema_model

    def validate(self, data: dict[str, Any]) -> tuple[bool, list[str]]:
        try:
            self.schema_model.model_validate(data)
        except ValidationError as exc:
            return False, [err["msg"] for err in exc.errors()]
        return True, []
