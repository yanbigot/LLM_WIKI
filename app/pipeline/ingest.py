from __future__ import annotations

from pathlib import Path

from app.loaders.html_loader import HTMLLoader
from app.loaders.md_loader import MarkdownLoader
from app.loaders.pdf_loader import PDFLoader
from app.loaders.txt_loader import TxtLoader
from app.utils.io import save_json


def ingest_directory(input_dir: Path, output_dir: Path) -> list[str]:
    loaders = [TxtLoader(), MarkdownLoader(), HTMLLoader(), PDFLoader()]
    created_ids: list[str] = []
    for path in input_dir.rglob("*"):
        if not path.is_file():
            continue
        loader = next((candidate for candidate in loaders if candidate.supports(path)), None)
        if loader is None:
            continue
        document = loader.load(path)
        save_json(output_dir / f"{document.doc_id}.json", document.model_dump())
        created_ids.append(document.doc_id)
    return created_ids
