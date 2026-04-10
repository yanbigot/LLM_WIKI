from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

from app.utils.io import list_json_files, load_json, save_json
from app.utils.text import dedupe_faq_items, dedupe_strings


def consolidate_task(validated_task_dir: Path, output_dir: Path, task: str) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for json_file in list_json_files(validated_task_dir):
        payload = load_json(json_file)
        if not payload["validation_passed"]:
            continue
        grouped[payload["doc_id"]].append(payload["final_output"])
    consolidated_docs = []
    for doc_id, artifacts in grouped.items():
        consolidated = consolidate_artifacts(doc_id, task, artifacts)
        save_json(output_dir / task / f"{doc_id}.json", consolidated)
        consolidated_docs.append(consolidated)
    corpus_summary = {
        "task": task,
        "documents": len(consolidated_docs),
        "doc_ids": [item["doc_id"] for item in consolidated_docs],
    }
    save_json(output_dir / task / "corpus_summary.json", corpus_summary)
    return corpus_summary


def consolidate_artifacts(doc_id: str, task: str, artifacts: list[dict[str, Any]]) -> dict[str, Any]:
    summary_parts: list[str] = []
    faq_items: list[dict[str, str]] = []
    rules: list[str] = []
    exceptions: list[str] = []
    concepts: list[str] = []
    entities: list[dict[str, Any]] = []
    relations: list[dict[str, Any]] = []
    decisions: list[str] = []
    action_items: list[str] = []
    participants: list[str] = []
    risks: list[str] = []
    for artifact in artifacts:
        summary_parts.extend([artifact.get("summary", "")])
        faq_items.extend(artifact.get("faq_items", []))
        rules.extend(artifact.get("rules", []))
        exceptions.extend(artifact.get("exceptions", []))
        concepts.extend(artifact.get("concepts", []))
        entities.extend(artifact.get("entities", []))
        relations.extend(artifact.get("relations", []))
        decisions.extend(artifact.get("decisions", []))
        action_items.extend(artifact.get("action_items", []))
        participants.extend(artifact.get("participants", []))
        risks.extend(artifact.get("risks", []))
    payload = {
        "doc_id": doc_id,
        "task": task,
        "summary": dedupe_strings(summary_parts),
    }
    if faq_items:
        payload["faq_items"] = dedupe_faq_items(faq_items)
    if rules:
        payload["rules"] = dedupe_strings(rules)
    if exceptions:
        payload["exceptions"] = dedupe_strings(exceptions)
    if concepts:
        payload["concepts"] = dedupe_strings(concepts)
    if entities:
        payload["entities"] = entities
    if relations:
        payload["relations"] = relations
    if decisions:
        payload["decisions"] = dedupe_strings(decisions)
    if action_items:
        payload["action_items"] = dedupe_strings(action_items)
    if participants:
        payload["participants"] = dedupe_strings(participants)
    if risks:
        payload["risks"] = dedupe_strings(risks)
    return payload
