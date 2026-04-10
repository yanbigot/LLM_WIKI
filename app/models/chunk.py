from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class Chunk(BaseModel):
    chunk_id: str
    doc_id: str
    profile_id: str
    section_title: Optional[str] = None
    text: str
    position: int
    token_estimate: Optional[int] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
