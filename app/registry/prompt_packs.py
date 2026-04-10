from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from app.constants import DEFAULT_PROFILE_ID
from app.utils.io import load_yaml


class PromptPackRegistry:
    def __init__(self, prompts_dir: Path) -> None:
        self._packs = {}
        for path in sorted(prompts_dir.rglob("*.yaml")):
            payload = load_yaml(path)
            self._packs[payload["id"]] = payload

    def get(self, prompt_pack_id: str) -> dict[str, Any]:
        try:
            return self._packs[prompt_pack_id]
        except KeyError as exc:
            raise KeyError(f"Unknown prompt pack: {prompt_pack_id}") from exc

    def resolve_for(self, *, task: str, profile: dict[str, Any], override: Optional[str] = None) -> dict[str, Any]:
        if override:
            return self.get(override)
        prompt_id = profile.get("default_prompt_packs", {}).get(task)
        if prompt_id:
            return self.get(prompt_id)
        fallback_id = f"{task}_{DEFAULT_PROFILE_ID}_v1"
        return self.get(fallback_id)
