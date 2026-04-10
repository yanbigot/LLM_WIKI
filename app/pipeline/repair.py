from __future__ import annotations

from typing import Any

from app.llm.base import LLMBackend
from app.registry.schema_registry import SchemaRegistry
from app.utils.text import parse_json_response


def repair_failed_result(
    *,
    result_payload: dict[str, Any],
    schema_name: str,
    llm_backend: LLMBackend,
    schema_registry: SchemaRegistry,
) -> dict[str, Any]:
    repair_system = (
        "Tu repars un JSON pour qu'il respecte strictement le schema demande. "
        "N'invente aucune information absente du JSON fourni."
    )
    repair_user = (
        f"Schema cible: {schema_name}\n"
        f"JSON actuel:\n{result_payload}\n"
        "Reecris uniquement un JSON valide."
    )
    raw = llm_backend.generate(system_prompt=repair_system, user_prompt=repair_user, options={"temperature": 0.0})
    parsed = parse_json_response(raw)
    schema_registry.get_model(schema_name).model_validate(parsed)
    return parsed
