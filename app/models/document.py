from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class Document(BaseModel):
    doc_id: str
    source_path: str
    source_type: str
    title: Optional[str] = None
    raw_text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class NormalizedDocument(BaseModel):
    doc_id: str
    profile_id: Optional[str] = None
    title: Optional[str] = None
    normalized_text: str
    sections: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
