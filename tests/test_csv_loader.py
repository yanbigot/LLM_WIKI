from __future__ import annotations

import shutil
from pathlib import Path

from app.loaders.csv_loader import CSVLoader


def test_csv_loader_renders_rows_and_ground_truth_role():
    base_dir = Path("tests_runtime") / "test_csv_loader" / "ground_truths"
    if base_dir.exists():
        shutil.rmtree(base_dir.parent)
    base_dir.mkdir(parents=True, exist_ok=True)
    path = base_dir / "faq_ground_truth.csv"
    path.write_text("question,answer\nHow?,Like this.\n", encoding="utf-8")

    document = CSVLoader().load(path)

    assert document.source_type == "csv"
    assert "question: How?" in document.raw_text
    assert document.metadata["document_role"] == "ground_truth"
    shutil.rmtree(base_dir.parent)
