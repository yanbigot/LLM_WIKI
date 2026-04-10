from __future__ import annotations

import shutil
from pathlib import Path

from app.loaders.txt_loader import TxtLoader


def test_txt_loader_reads_file():
    base_dir = Path("tests_runtime") / "test_loaders"
    if base_dir.exists():
        shutil.rmtree(base_dir)
    base_dir.mkdir(parents=True, exist_ok=True)
    path = base_dir / "sample.txt"
    path.write_text("hello world", encoding="utf-8")
    document = TxtLoader().load(path)
    assert document.source_type == "txt"
    assert document.raw_text == "hello world"
    assert document.doc_id
    shutil.rmtree(base_dir)
