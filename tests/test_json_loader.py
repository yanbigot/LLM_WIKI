from __future__ import annotations

import json
import shutil
from pathlib import Path

from app.loaders.json_loader import JSONLoader


def test_json_loader_extracts_document_intelligence_content():
    base_dir = Path("tests_runtime") / "test_json_loader"
    if base_dir.exists():
        shutil.rmtree(base_dir)
    base_dir.mkdir(parents=True, exist_ok=True)
    path = base_dir / "policy_docint.json"
    path.write_text(
        json.dumps(
            {
                "analyzeResult": {
                    "content": "Security policy. Employees must badge in. Exception: escorted visitors."
                }
            }
        ),
        encoding="utf-8",
    )

    document = JSONLoader().load(path)

    assert document.source_type == "json"
    assert document.metadata["json_kind"] == "document_intelligence"
    assert "Employees must badge in" in document.raw_text
    shutil.rmtree(base_dir)
