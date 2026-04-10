from __future__ import annotations

import shutil
from pathlib import Path

from app.llm.mock_backend import MockBackend
from app.pipeline.chunk import chunk_documents
from app.pipeline.classify import classify_documents
from app.pipeline.compile import compile_documents
from app.pipeline.consolidate import consolidate_task
from app.pipeline.export import export_task
from app.pipeline.ingest import ingest_directory
from app.pipeline.normalize import normalize_documents
from app.registry.prompt_packs import PromptPackRegistry
from app.registry.schema_registry import SchemaRegistry
from app.registry.source_profiles import SourceProfileRegistry


def test_end_to_end_pipeline():
    base_dir = Path("tests_runtime") / "integration"
    if base_dir.exists():
        shutil.rmtree(base_dir)
    raw_dir = base_dir / "raw"
    ingested_dir = base_dir / "ingested"
    normalized_dir = base_dir / "normalized"
    chunks_dir = base_dir / "chunks"
    compiled_dir = base_dir / "compiled"
    validated_dir = base_dir / "validated"
    consolidated_dir = base_dir / "consolidated"
    exports_dir = base_dir / "exports"
    reports_dir = base_dir / "reports"
    for item in [raw_dir, ingested_dir, normalized_dir, chunks_dir, compiled_dir, validated_dir, consolidated_dir, exports_dir, reports_dir]:
        item.mkdir(parents=True, exist_ok=True)

    (raw_dir / "a.txt").write_text("Policy must be followed. Exception: emergency only.", encoding="utf-8")
    (raw_dir / "b.md").write_text("# Notes\nConcept A means baseline.\nConcept B means override.", encoding="utf-8")

    ingest_directory(raw_dir, ingested_dir)
    normalize_documents(ingested_dir, normalized_dir)
    classify_documents(normalized_dir)
    profiles = SourceProfileRegistry(Path("profiles").resolve())
    chunk_documents(normalized_dir, chunks_dir, profiles)
    compile_documents(
        chunks_dir=chunks_dir,
        normalized_dir=normalized_dir,
        compiled_dir=compiled_dir,
        validated_dir=validated_dir,
        reports_dir=reports_dir,
        task="faq_extraction",
        llm_backend=MockBackend(),
        source_profiles=profiles,
        prompt_packs=PromptPackRegistry(Path("prompts").resolve()),
        schema_registry=SchemaRegistry(Path("schemas").resolve()),
    )
    consolidate_task(validated_dir / "faq_extraction", consolidated_dir, "faq_extraction")
    exported = export_task(consolidated_dir, exports_dir, "faq_extraction", "markdown")

    assert exported
    assert (reports_dir / "compilation_report.json").exists()
    assert (consolidated_dir / "faq_extraction" / "corpus_summary.json").exists()
    shutil.rmtree(base_dir)
