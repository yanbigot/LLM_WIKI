from __future__ import annotations

from pathlib import Path

from app.loaders.base import BaseLoader
from app.loaders.csv_loader import infer_document_role
from app.models.document import Document
from app.utils.ids import make_doc_id


class HTMLLoader(BaseLoader):
    def supports(self, path: Path) -> bool:
        return path.suffix.lower() in {".html", ".htm"}

    def load(self, path: Path) -> Document:
        return Document(
            doc_id=make_doc_id(path),
            source_path=str(path.resolve()),
            source_type="html",
            title=path.stem,
            raw_text=path.read_text(encoding="utf-8"),
            metadata={"suffix": path.suffix.lower(), "document_role": infer_document_role(path)},
        )
