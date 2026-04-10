from __future__ import annotations

from app.models.schemas import FAQSchemaModel
from app.pipeline.validate import BaseValidator


def test_validate_faq_schema():
    payload = {
        "summary": "Summary",
        "faq_items": [{"question": "Q?", "answer": "A."}],
        "rules": [],
        "exceptions": [],
        "concepts": ["concept"],
        "source_quotes": [],
    }
    ok, warnings = BaseValidator(FAQSchemaModel).validate(payload)
    assert ok is True
    assert warnings == []
