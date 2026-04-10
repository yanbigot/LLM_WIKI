from __future__ import annotations

from app.models.document import NormalizedDocument
from app.pipeline.classify import classify_profile


def test_classify_transcript():
    normalized = NormalizedDocument(
        doc_id="doc-1",
        normalized_text="Speaker A: Hello\nSpeaker B: Hi\nAction item: send notes\nDecision: proceed",
        metadata={"source_type": "txt"},
    )
    assert classify_profile(normalized) == "meeting_transcript"
