from __future__ import annotations

from pydantic import BaseModel, Field

from app.models.artifacts import Entity, FAQItem, Relation


class FAQSchemaModel(BaseModel):
    summary: str
    faq_items: list[FAQItem]
    rules: list[str] = Field(default_factory=list)
    exceptions: list[str] = Field(default_factory=list)
    concepts: list[str] = Field(default_factory=list)
    source_quotes: list[str] = Field(default_factory=list)


class RulesSchemaModel(BaseModel):
    summary: str
    rules: list[str] = Field(default_factory=list)
    exceptions: list[str] = Field(default_factory=list)
    source_quotes: list[str] = Field(default_factory=list)


class ConceptsSchemaModel(BaseModel):
    summary: str
    concepts: list[str] = Field(default_factory=list)
    definitions: list[str] = Field(default_factory=list)
    source_quotes: list[str] = Field(default_factory=list)


class EntityRelationSchemaModel(BaseModel):
    summary: str = ""
    entities: list[Entity] = Field(default_factory=list)
    relations: list[Relation] = Field(default_factory=list)


class MeetingSchemaModel(BaseModel):
    summary: str
    decisions: list[str] = Field(default_factory=list)
    action_items: list[str] = Field(default_factory=list)
    participants: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
