from __future__ import annotations

import json
from typing import Any, Optional

from app.llm.base import LLMBackend


class MockBackend(LLMBackend):
    def __init__(self, canned_response: Optional[dict[str, Any]] = None) -> None:
        self.canned_response = canned_response or {
            "summary": "Synthetic output for testing.",
            "faq_items": [{"question": "What is this?", "answer": "A test artifact."}],
            "rules": [],
            "exceptions": [],
            "concepts": ["test"],
            "source_quotes": [],
        }

    def generate(self, *, system_prompt: str, user_prompt: str, options: dict[str, Any]) -> str:
        return json.dumps(self.canned_response)
