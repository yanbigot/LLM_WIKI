from __future__ import annotations

import logging
from pathlib import Path

from app.loaders.csv_loader import CSVLoader
from app.loaders.excel_loader import ExcelLoader
from app.loaders.ground_truth_json_loader import GroundTruthJSONLoader
from app.loaders.html_loader import HTMLLoader
from app.loaders.json_loader import JSONLoader
from app.loaders.md_loader import MarkdownLoader
from app.loaders.pdf_loader import PDFLoader
from app.loaders.pptx_loader import PowerPointLoader
from app.loaders.txt_loader import TxtLoader
from app.utils.io import save_json


def ingest_directory(input_dir: Path, output_dir: Path) -> list[str]:
    loaders = [
        GroundTruthJSONLoader(),
        JSONLoader(),
        TxtLoader(),
        MarkdownLoader(),
        HTMLLoader(),
        PDFLoader(),
        CSVLoader(),
        ExcelLoader(),
        PowerPointLoader(),
    ]
    created_ids: list[str] = []
    for path in input_dir.rglob("*"):
        if not path.is_file():
            continue
        loader = next((candidate for candidate in loaders if candidate.supports(path)), None)
        if loader is None:
            continue
        try:
            document = loader.load(path)
        except Exception as exc:
            logging.warning("Skipping %s during ingestion: %s", path, exc)
            continue
        save_json(output_dir / f"{document.doc_id}.json", document.model_dump())
        created_ids.append(document.doc_id)
    return created_ids
