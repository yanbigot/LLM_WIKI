from __future__ import annotations

from pathlib import Path

from app.loaders.base import BaseLoader
from app.loaders.csv_loader import infer_document_role
from app.models.document import Document
from app.utils.ids import make_doc_id


class PDFLoader(BaseLoader):
    def supports(self, path: Path) -> bool:
        return path.suffix.lower() == ".pdf"

    def load(self, path: Path) -> Document:
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("PDF support requires the 'pypdf' package.") from exc
        reader = PdfReader(str(path))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        return Document(
            doc_id=make_doc_id(path),
            source_path=str(path.resolve()),
            source_type="pdf",
            title=(reader.metadata.title if reader.metadata else None) or path.stem,
            raw_text=text,
            metadata={"pages": len(reader.pages), "suffix": path.suffix.lower(), "document_role": infer_document_role(path)},
        )
