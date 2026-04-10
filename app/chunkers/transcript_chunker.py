from __future__ import annotations

from app.chunkers.base import BaseChunker
from app.models.chunk import Chunk
from app.models.document import NormalizedDocument
from app.utils.ids import make_chunk_id
from app.utils.text import estimate_tokens


class TranscriptChunker(BaseChunker):
    def __init__(self, max_words: int = 350) -> None:
        self.max_words = max_words

    def chunk(self, document: NormalizedDocument) -> list[Chunk]:
        chunks: list[Chunk] = []
        buffer: list[str] = []
        position = 1
        for line in document.normalized_text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            buffer.append(stripped)
            if len(" ".join(buffer).split()) >= self.max_words or ":" in stripped[:40]:
                text = "\n".join(buffer)
                chunks.append(
                    Chunk(
                        chunk_id=make_chunk_id(document.doc_id, position),
                        doc_id=document.doc_id,
                        profile_id=document.profile_id or "meeting_transcript",
                        section_title="Transcript",
                        text=text,
                        position=position,
                        token_estimate=estimate_tokens(text),
                    )
                )
                buffer = []
                position += 1
        if buffer:
            text = "\n".join(buffer)
            chunks.append(
                Chunk(
                    chunk_id=make_chunk_id(document.doc_id, position),
                    doc_id=document.doc_id,
                    profile_id=document.profile_id or "meeting_transcript",
                    section_title="Transcript",
                    text=text,
                    position=position,
                    token_estimate=estimate_tokens(text),
                )
            )
        return chunks
