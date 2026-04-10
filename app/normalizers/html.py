from __future__ import annotations

from bs4 import BeautifulSoup

from app.models.document import Document, NormalizedDocument
from app.normalizers.base import BaseNormalizer
from app.utils.text import collapse_whitespace, split_sections


class HTMLNormalizer(BaseNormalizer):
    def normalize(self, document: Document) -> NormalizedDocument:
        soup = BeautifulSoup(document.raw_text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = soup.get_text("\n")
        normalized_text = collapse_whitespace(text)
        return NormalizedDocument(
            doc_id=document.doc_id,
            title=document.title,
            normalized_text=normalized_text,
            sections=split_sections(normalized_text),
            metadata={**document.metadata, "source_type": document.source_type},
        )
