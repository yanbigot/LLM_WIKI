from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class LLMBackend(ABC):
    @abstractmethod
    def generate(self, *, system_prompt: str, user_prompt: str, options: dict[str, Any]) -> str:
        raise NotImplementedError
