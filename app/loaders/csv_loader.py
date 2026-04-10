from __future__ import annotations

import csv
from pathlib import Path

from app.loaders.base import BaseLoader
from app.models.document import Document
from app.utils.ids import make_doc_id


class CSVLoader(BaseLoader):
    def supports(self, path: Path) -> bool:
        return path.suffix.lower() == ".csv"

    def load(self, path: Path) -> Document:
        with path.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        raw_text = render_table(rows)
        metadata = {
            "suffix": path.suffix.lower(),
            "columns": rows[0] if rows else [],
            "row_count": max(0, len(rows) - 1),
            "document_role": infer_document_role(path),
        }
        return Document(
            doc_id=make_doc_id(path),
            source_path=str(path.resolve()),
            source_type="csv",
            title=path.stem,
            raw_text=raw_text,
            metadata=metadata,
        )


def render_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    header = rows[0]
    rendered_rows = []
    for index, row in enumerate(rows[1:], start=1):
        pairs = [f"{column}: {value}" for column, value in zip(header, row) if value]
        rendered_rows.append(f"Row {index}\n" + "\n".join(pairs))
    if not rendered_rows:
        rendered_rows.append("Columns\n" + "\n".join(header))
    return "\n\n".join(rendered_rows)


def infer_document_role(path: Path) -> str:
    lower_path = str(path).lower()
    if "ground_truth" in lower_path or "ground-truth" in lower_path or "groundtruth" in lower_path:
        return "ground_truth"
    return "source"
