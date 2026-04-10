from __future__ import annotations

import httpx

from app.config import AppConfig
from app.llm.base import LLMBackend


class OllamaBackend(LLMBackend):
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def generate(self, *, system_prompt: str, user_prompt: str, options: dict[str, object]) -> str:
        payload = {
            "model": options.get("model", self.config.ollama_model),
            "system": system_prompt,
            "prompt": user_prompt,
            "stream": False,
            "options": {
                "temperature": options.get("temperature", 0.1),
                "top_p": options.get("top_p", 1.0),
            },
        }
        with httpx.Client(timeout=self.config.request_timeout_seconds) as client:
            response = client.post(f"{self.config.ollama_base_url}/api/generate", json=payload)
            response.raise_for_status()
        return response.json()["response"]
