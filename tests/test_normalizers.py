from __future__ import annotations

from app.models.document import Document
from app.normalizers.html import HTMLNormalizer


def test_html_normalizer_strips_script_and_tags():
    document = Document(
        doc_id="doc-1",
        source_path="test.html",
        source_type="html",
        title="Test",
        raw_text="<html><body><h1>Title</h1><script>alert(1)</script><p>Hello</p></body></html>",
    )
    normalized = HTMLNormalizer().normalize(document)
    assert "alert" not in normalized.normalized_text
    assert "Title" in normalized.normalized_text
    assert "Hello" in normalized.normalized_text
