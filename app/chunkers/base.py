from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.chunk import Chunk
from app.models.document import NormalizedDocument


class BaseChunker(ABC):
    @abstractmethod
    def chunk(self, document: NormalizedDocument) -> list[Chunk]:
        raise NotImplementedError
