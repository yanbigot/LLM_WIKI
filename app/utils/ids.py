from __future__ import annotations

import hashlib
from pathlib import Path


def make_doc_id(path: Path) -> str:
    digest = hashlib.sha1(str(path.resolve()).encode("utf-8")).hexdigest()[:12]
    return f"{path.stem.lower().replace(' ', '_')}-{digest}"


def make_chunk_id(doc_id: str, position: int) -> str:
    return f"{doc_id}-chunk-{position:04d}"
