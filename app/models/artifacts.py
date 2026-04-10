from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class FAQItem(BaseModel):
    question: str
    answer: str


class CompiledFAQArtifact(BaseModel):
    chunk_id: str
    summary: str
    faq_items: list[FAQItem]
    rules: list[str] = Field(default_factory=list)
    exceptions: list[str] = Field(default_factory=list)
    concepts: list[str] = Field(default_factory=list)
    source_quotes: list[str] = Field(default_factory=list)


class Entity(BaseModel):
    name: str
    type: str
    aliases: list[str] = Field(default_factory=list)


class Relation(BaseModel):
    source: str
    target: str
    relation: str


class CompiledEntityArtifact(BaseModel):
    chunk_id: str
    entities: list[Entity] = Field(default_factory=list)
    relations: list[Relation] = Field(default_factory=list)


class CompilationResult(BaseModel):
    chunk_id: str
    doc_id: str
    task: str
    profile_id: str
    prompt_pack_id: str
    schema_name: str
    model_name: str
    rendered_prompt: dict[str, str]
    raw_response_text: str
    parsed_output: dict[str, Any]
    repaired_output: Optional[dict[str, Any]] = None
    validation_passed: bool
    warnings: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
