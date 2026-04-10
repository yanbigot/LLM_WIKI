from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class AppPaths(BaseModel):
    root: Path
    data_dir: Path
    raw_dir: Path
    ingested_dir: Path
    normalized_dir: Path
    chunks_dir: Path
    compiled_dir: Path
    validated_dir: Path
    consolidated_dir: Path
    exports_dir: Path
    reports_dir: Path
    prompts_dir: Path
    profiles_dir: Path
    schemas_dir: Path


class AppConfig(BaseModel):
    paths: AppPaths
    openai_base_url: str = Field(default="https://api.openai.com/v1")
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_model: str = "llama3.1"
    request_timeout_seconds: float = 120.0


def load_config(root: Optional[Path] = None) -> AppConfig:
    root_dir = (root or Path(__file__).resolve().parent.parent).resolve()
    data_dir = root_dir / "data"
    paths = AppPaths(
        root=root_dir,
        data_dir=data_dir,
        raw_dir=data_dir / "raw",
        ingested_dir=data_dir / "ingested",
        normalized_dir=data_dir / "normalized",
        chunks_dir=data_dir / "chunks",
        compiled_dir=data_dir / "compiled",
        validated_dir=data_dir / "validated",
        consolidated_dir=data_dir / "consolidated",
        exports_dir=data_dir / "exports",
        reports_dir=data_dir / "reports",
        prompts_dir=root_dir / "prompts",
        profiles_dir=root_dir / "profiles",
        schemas_dir=root_dir / "schemas",
    )
    return AppConfig(paths=paths)
