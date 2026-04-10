from __future__ import annotations

import httpx

from app.config import AppConfig
from app.llm.base import LLMBackend


class OpenAIBackend(LLMBackend):
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        if not config.openai_api_key:
            raise ValueError("Missing OPENAI_API_KEY-compatible configuration.")

    def generate(self, *, system_prompt: str, user_prompt: str, options: dict[str, object]) -> str:
        payload = {
            "model": options.get("model", self.config.openai_model),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": options.get("temperature", 0.1),
            "top_p": options.get("top_p", 1.0),
        }
        with httpx.Client(timeout=self.config.request_timeout_seconds) as client:
            response = client.post(
                f"{self.config.openai_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.config.openai_api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
