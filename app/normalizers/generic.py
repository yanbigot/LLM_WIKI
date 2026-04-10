from __future__ import annotations

from app.models.document import Document, NormalizedDocument
from app.normalizers.base import BaseNormalizer
from app.utils.text import collapse_whitespace, split_sections


class GenericNormalizer(BaseNormalizer):
    def normalize(self, document: Document) -> NormalizedDocument:
        normalized_text = collapse_whitespace(document.raw_text)
        return NormalizedDocument(
            doc_id=document.doc_id,
            title=document.title,
            normalized_text=normalized_text,
            sections=split_sections(normalized_text),
            metadata={**document.metadata, "source_type": document.source_type},
        )
