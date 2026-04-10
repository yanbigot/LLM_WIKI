from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def tmp_workspace(tmp_path: Path) -> Path:
    for name in ["raw", "ingested", "normalized", "chunks", "compiled", "validated", "consolidated", "exports", "reports"]:
        (tmp_path / name).mkdir(parents=True, exist_ok=True)
    return tmp_path
