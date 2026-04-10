from __future__ import annotations

from pathlib import Path
from typing import Any

from app.constants import DEFAULT_PROFILE_ID
from app.utils.io import load_yaml


class SourceProfileRegistry:
    def __init__(self, profiles_dir: Path) -> None:
        self._profiles = {}
        for path in sorted(profiles_dir.glob("*.yaml")):
            payload = load_yaml(path)
            self._profiles[payload["id"]] = payload

    def get(self, profile_id: str) -> dict[str, Any]:
        try:
            return self._profiles[profile_id]
        except KeyError as exc:
            raise KeyError(f"Unknown source profile: {profile_id}") from exc

    def fallback(self) -> dict[str, Any]:
        return self.get(DEFAULT_PROFILE_ID)

    def all(self) -> dict[str, dict[str, Any]]:
        return dict(self._profiles)
