from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.document import Document, NormalizedDocument


class BaseNormalizer(ABC):
    @abstractmethod
    def normalize(self, document: Document) -> NormalizedDocument:
        raise NotImplementedError
