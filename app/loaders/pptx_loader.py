from __future__ import annotations

from pathlib import Path

from app.loaders.base import BaseLoader
from app.loaders.csv_loader import infer_document_role
from app.models.document import Document
from app.utils.ids import make_doc_id


class PowerPointLoader(BaseLoader):
    def supports(self, path: Path) -> bool:
        return path.suffix.lower() == ".pptx"

    def load(self, path: Path) -> Document:
        try:
            from pptx import Presentation
        except ImportError as exc:
            raise RuntimeError("PowerPoint support requires the 'python-pptx' package.") from exc
        presentation = Presentation(str(path))
        slide_texts = []
        for index, slide in enumerate(presentation.slides, start=1):
            parts = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    parts.append(shape.text.strip())
            if parts:
                slide_texts.append(f"Slide {index}\n" + "\n".join(parts))
        return Document(
            doc_id=make_doc_id(path),
            source_path=str(path.resolve()),
            source_type="pptx",
            title=path.stem,
            raw_text="\n\n".join(slide_texts),
            metadata={
                "suffix": path.suffix.lower(),
                "slide_count": len(presentation.slides),
                "document_role": infer_document_role(path),
            },
        )
