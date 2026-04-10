from __future__ import annotations

from pathlib import Path

from app.chunkers.section_chunker import SectionChunker
from app.chunkers.transcript_chunker import TranscriptChunker
from app.constants import DEFAULT_CHUNK_MAX_WORDS, DEFAULT_CHUNK_MIN_WORDS
from app.models.document import NormalizedDocument
from app.registry.source_profiles import SourceProfileRegistry
from app.utils.io import list_json_files, load_json, save_json


def chunk_document(normalized_doc: NormalizedDocument, profile: dict) -> list[dict]:
    strategy = profile.get("chunking_strategy", {}).get("type", "section_chunker")
    if strategy == "transcript_chunker":
        chunker = TranscriptChunker(max_words=profile.get("chunking_strategy", {}).get("max_words", 350))
    else:
        chunker = SectionChunker(
            max_words=profile.get("chunking_strategy", {}).get("max_words", DEFAULT_CHUNK_MAX_WORDS),
            min_words=profile.get("chunking_strategy", {}).get("min_words", DEFAULT_CHUNK_MIN_WORDS),
        )
    return [chunk.model_dump() for chunk in chunker.chunk(normalized_doc)]


def chunk_documents(normalized_dir: Path, chunks_dir: Path, profile_registry: SourceProfileRegistry) -> list[str]:
    created: list[str] = []
    for json_file in list_json_files(normalized_dir):
        normalized = NormalizedDocument.model_validate(load_json(json_file))
        if normalized.metadata.get("document_role") == "ground_truth":
            continue
        profile = profile_registry.get(normalized.profile_id or "unknown_generic")
        payload = {
            "doc_id": normalized.doc_id,
            "profile_id": normalized.profile_id,
            "chunks": chunk_document(normalized, profile),
        }
        save_json(chunks_dir / f"{normalized.doc_id}.json", payload)
        created.append(normalized.doc_id)
    return created
