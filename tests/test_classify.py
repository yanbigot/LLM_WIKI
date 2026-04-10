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


def test_classify_spreadsheet_faq():
    normalized = NormalizedDocument(
        doc_id="doc-2",
        normalized_text="Row 1\nquestion: How do I reset my password?\nanswer: Use the reset link.\n",
        metadata={"source_type": "csv", "document_role": "source"},
    )
    assert classify_profile(normalized) == "faq_spreadsheet"


def test_classify_document_intelligence_policy_json():
    normalized = NormalizedDocument(
        doc_id="doc-3",
        normalized_text="Security policy. Employees must badge in. Exception: escorted visitors.",
        metadata={"source_type": "json", "document_role": "source", "json_kind": "document_intelligence"},
    )
    assert classify_profile(normalized) == "policy_docint_json"
