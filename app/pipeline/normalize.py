from __future__ import annotations

from pathlib import Path

from app.models.document import Document
from app.normalizers.generic import GenericNormalizer
from app.normalizers.html import HTMLNormalizer
from app.normalizers.pdf import PDFNormalizer
from app.utils.io import list_json_files, load_json, save_json


def normalize_documents(ingested_dir: Path, normalized_dir: Path) -> list[str]:
    created_ids: list[str] = []
    for json_file in list_json_files(ingested_dir):
        document = Document.model_validate(load_json(json_file))
        if document.source_type == "html":
            normalizer = HTMLNormalizer()
        elif document.source_type == "pdf":
            normalizer = PDFNormalizer()
        else:
            normalizer = GenericNormalizer()
        normalized = normalizer.normalize(document)
        save_json(normalized_dir / f"{normalized.doc_id}.json", normalized.model_dump())
        created_ids.append(normalized.doc_id)
    return created_ids
