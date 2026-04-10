from __future__ import annotations

from collections import Counter

from app.models.document import Document, NormalizedDocument
from app.normalizers.base import BaseNormalizer
from app.utils.text import collapse_whitespace, split_sections


class PDFNormalizer(BaseNormalizer):
    def normalize(self, document: Document) -> NormalizedDocument:
        lines = [line.strip() for line in document.raw_text.splitlines()]
        counts = Counter(line for line in lines if len(line) > 3)
        repeated = {line for line, count in counts.items() if count >= 3}
        filtered = [line for line in lines if line and line not in repeated]
        normalized_text = collapse_whitespace("\n".join(filtered))
        return NormalizedDocument(
            doc_id=document.doc_id,
            title=document.title,
            normalized_text=normalized_text,
            sections=split_sections(normalized_text),
            metadata={**document.metadata, "source_type": document.source_type},
        )
