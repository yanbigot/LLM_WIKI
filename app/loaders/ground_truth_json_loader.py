from __future__ import annotations

from pathlib import Path

from app.loaders.base import BaseLoader
from app.models.document import Document
from app.utils.ids import make_doc_id


class GroundTruthJSONLoader(BaseLoader):
    def supports(self, path: Path) -> bool:
        lower_path = str(path).lower()
        return path.suffix.lower() == ".json" and (
            "ground_truth" in lower_path or "ground-truth" in lower_path or "groundtruth" in lower_path
        )

    def load(self, path: Path) -> Document:
        raw_text = path.read_text(encoding="utf-8")
        return Document(
            doc_id=make_doc_id(path),
            source_path=str(path.resolve()),
            source_type="ground_truth_json",
            title=path.stem,
            raw_text=raw_text,
            metadata={"suffix": path.suffix.lower(), "document_role": "ground_truth"},
        )
