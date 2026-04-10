from __future__ import annotations

from pathlib import Path
from typing import Type

from pydantic import BaseModel

from app.models.schemas import (
    ConceptsSchemaModel,
    EntityRelationSchemaModel,
    FAQSchemaModel,
    MeetingSchemaModel,
    RulesSchemaModel,
)


class SchemaRegistry:
    def __init__(self, schemas_dir: Path) -> None:
        self.schemas_dir = schemas_dir
        self._models: dict[str, Type[BaseModel]] = {
            "faq_schema": FAQSchemaModel,
            "rules_schema": RulesSchemaModel,
            "concepts_schema": ConceptsSchemaModel,
            "entity_relation_schema": EntityRelationSchemaModel,
            "meeting_schema": MeetingSchemaModel,
        }

    def get_model(self, schema_name: str) -> Type[BaseModel]:
        try:
            return self._models[schema_name]
        except KeyError as exc:
            raise KeyError(f"Unknown schema: {schema_name}") from exc

    def get_schema_path(self, schema_name: str) -> Path:
        return self.schemas_dir / f"{schema_name}.json"
