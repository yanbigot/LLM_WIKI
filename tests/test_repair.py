from __future__ import annotations

from pathlib import Path

from app.llm.mock_backend import MockBackend
from app.pipeline.repair import repair_failed_result
from app.registry.schema_registry import SchemaRegistry


def test_repair_invalid_json():
    backend = MockBackend(
        {
            "summary": "Summary",
            "faq_items": [{"question": "Q?", "answer": "A."}],
            "rules": [],
            "exceptions": [],
            "concepts": ["concept"],
            "source_quotes": [],
        }
    )
    repaired = repair_failed_result(
        result_payload={"summary": "broken"},
        schema_name="faq_schema",
        llm_backend=backend,
        schema_registry=SchemaRegistry(Path("schemas").resolve()),
    )
    assert repaired["summary"] == "Summary"
