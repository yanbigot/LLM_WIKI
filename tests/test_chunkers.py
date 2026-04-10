from __future__ import annotations

from app.chunkers.section_chunker import SectionChunker
from app.models.document import NormalizedDocument


def test_section_chunker_splits_sections():
    normalized = NormalizedDocument(
        doc_id="doc-1",
        profile_id="markdown_note",
        normalized_text="# Alpha\n" + "word " * 140 + "\n# Beta\n" + "term " * 140,
        sections=[
            {"title": "Alpha", "text": "word " * 140},
            {"title": "Beta", "text": "term " * 140},
        ],
    )
    chunks = SectionChunker(max_words=120, min_words=60).chunk(normalized)
    assert len(chunks) >= 2
    assert chunks[0].section_title == "Alpha"
