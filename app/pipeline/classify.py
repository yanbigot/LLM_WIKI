from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.constants import DEFAULT_PROFILE_ID
from app.models.document import NormalizedDocument
from app.utils.io import list_json_files, load_json, save_json


def classify_profile(normalized_doc: NormalizedDocument) -> str:
    text = normalized_doc.normalized_text[:4000].lower()
    source_type = normalized_doc.metadata.get("source_type")
    json_kind = normalized_doc.metadata.get("json_kind")
    if normalized_doc.metadata.get("document_role") == "ground_truth":
        return "ground_truth_reference"
    if source_type in {"csv", "xlsx"} and has_faq_signals(text):
        return "faq_spreadsheet"
    if source_type == "json" and json_kind == "faq_like" and has_faq_signals(text):
        return "faq_spreadsheet"
    if source_type == "json" and json_kind == "document_intelligence" and has_policy_signals(text):
        return "policy_docint_json"
    if looks_like_transcript(text):
        return "meeting_transcript"
    if source_type == "html" and has_faq_signals(text):
        return "faq_html"
    if source_type == "pdf" and has_policy_signals(text):
        return "policy_pdf"
    if source_type == "json" and has_policy_signals(text):
        return "policy_docint_json"
    if source_type == "pptx" and has_policy_signals(text):
        return "policy_pdf"
    if source_type in {"md", "markdown"}:
        return "markdown_note"
    return DEFAULT_PROFILE_ID


def classify_documents(normalized_dir: Path, profile_override: Optional[str] = None) -> list[str]:
    classified_ids: list[str] = []
    for json_file in list_json_files(normalized_dir):
        normalized = NormalizedDocument.model_validate(load_json(json_file))
        normalized.profile_id = profile_override or classify_profile(normalized)
        save_json(json_file, normalized.model_dump())
        classified_ids.append(normalized.doc_id)
    return classified_ids


def looks_like_transcript(text: str) -> bool:
    transcript_markers = ["speaker", "agenda", "action item", "meeting", "decision"]
    colon_lines = sum(1 for line in text.splitlines() if ":" in line[:40])
    return colon_lines >= 2 or sum(marker in text for marker in transcript_markers) >= 2


def has_faq_signals(text: str) -> bool:
    signals = ["faq", "question", "answer", "how do i", "what is", "help"]
    return sum(signal in text for signal in signals) >= 2


def has_policy_signals(text: str) -> bool:
    signals = ["policy", "must", "shall", "required", "exception", "prohibited"]
    return sum(signal in text for signal in signals) >= 2
