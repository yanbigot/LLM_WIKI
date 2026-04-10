from __future__ import annotations

from app.chunkers.base import BaseChunker
from app.models.chunk import Chunk
from app.models.document import NormalizedDocument
from app.utils.ids import make_chunk_id
from app.utils.text import estimate_tokens, words


class SectionChunker(BaseChunker):
    def __init__(self, max_words: int = 450, min_words: int = 120) -> None:
        self.max_words = max_words
        self.min_words = min_words

    def chunk(self, document: NormalizedDocument) -> list[Chunk]:
        chunks: list[Chunk] = []
        position = 1
        sections = document.sections or [{"title": document.title or "Document", "text": document.normalized_text}]
        for section in sections:
            section_words = words(section["text"])
            if not section_words:
                continue
            for idx in range(0, len(section_words), self.max_words):
                part = section_words[idx : idx + self.max_words]
                if idx and len(part) < self.min_words and chunks:
                    previous = chunks[-1]
                    previous.text = f"{previous.text}\n\n{' '.join(part)}".strip()
                    previous.token_estimate = estimate_tokens(previous.text)
                    continue
                text = " ".join(part)
                chunks.append(
                    Chunk(
                        chunk_id=make_chunk_id(document.doc_id, position),
                        doc_id=document.doc_id,
                        profile_id=document.profile_id or "unknown_generic",
                        section_title=section.get("title"),
                        text=text,
                        position=position,
                        token_estimate=estimate_tokens(text),
                    )
                )
                position += 1
        return chunks
