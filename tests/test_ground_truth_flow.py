from __future__ import annotations

import json
import shutil
from pathlib import Path

from app.pipeline.chunk import chunk_documents
from app.pipeline.classify import classify_documents
from app.pipeline.ingest import ingest_directory
from app.pipeline.normalize import normalize_documents
from app.registry.source_profiles import SourceProfileRegistry


def test_ground_truth_is_not_chunked():
    base_dir = Path("tests_runtime") / "ground_truth_flow"
    if base_dir.exists():
        shutil.rmtree(base_dir)
    raw_dir = base_dir / "raw" / "ground_truths"
    ingested_dir = base_dir / "ingested"
    normalized_dir = base_dir / "normalized"
    chunks_dir = base_dir / "chunks"
    for item in [raw_dir, ingested_dir, normalized_dir, chunks_dir]:
        item.mkdir(parents=True, exist_ok=True)

    (raw_dir / "faq_ground_truth.json").write_text(
        json.dumps({"question": "How?", "answer": "Like this."}),
        encoding="utf-8",
    )

    ingest_directory(base_dir / "raw", ingested_dir)
    normalize_documents(ingested_dir, normalized_dir)
    classify_documents(normalized_dir)
    profiles = SourceProfileRegistry(Path("profiles").resolve())
    chunk_documents(normalized_dir, chunks_dir, profiles)

    assert list(chunks_dir.glob("*.json")) == []
    shutil.rmtree(base_dir)
