from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.loaders.base import BaseLoader
from app.loaders.csv_loader import infer_document_role
from app.models.document import Document
from app.utils.ids import make_doc_id


class JSONLoader(BaseLoader):
    def supports(self, path: Path) -> bool:
        return path.suffix.lower() == ".json"

    def load(self, path: Path) -> Document:
        payload = json.loads(path.read_text(encoding="utf-8"))
        extracted_text = extract_json_text(payload)
        metadata = {
            "suffix": path.suffix.lower(),
            "document_role": infer_document_role(path),
            "json_kind": infer_json_kind(payload),
            "top_level_keys": sorted(payload.keys()) if isinstance(payload, dict) else [],
        }
        return Document(
            doc_id=make_doc_id(path),
            source_path=str(path.resolve()),
            source_type="json",
            title=path.stem,
            raw_text=extracted_text,
            metadata=metadata,
        )


def infer_json_kind(payload: Any) -> str:
    if isinstance(payload, dict):
        if "analyzeResult" in payload or "paragraphs" in payload or "pages" in payload:
            return "document_intelligence"
        if "faq_items" in payload or ("question" in payload and "answer" in payload):
            return "faq_like"
    return "generic_json"


def extract_json_text(payload: Any) -> str:
    lines = _extract_lines(payload)
    return "\n".join(line for line in lines if line.strip()).strip()


def _extract_lines(payload: Any, prefix: str = "") -> list[str]:
    if isinstance(payload, dict):
        if isinstance(payload.get("content"), str) and payload["content"].strip():
            return [payload["content"].strip()]
        if "analyzeResult" in payload:
            return _extract_lines(payload["analyzeResult"], prefix="analyzeResult")
        lines: list[str] = []
        for key, value in payload.items():
            child_prefix = f"{prefix}.{key}" if prefix else key
            lines.extend(_extract_lines(value, child_prefix))
        return lines
    if isinstance(payload, list):
        lines: list[str] = []
        for index, item in enumerate(payload, start=1):
            child_prefix = f"{prefix}[{index}]"
            lines.extend(_extract_lines(item, child_prefix))
        return lines
    if isinstance(payload, (str, int, float, bool)):
        text = str(payload).strip()
        if not text:
            return []
        if prefix:
            return [f"{prefix}: {text}"]
        return [text]
    return []
