from __future__ import annotations

import json
import re
from typing import Any


def collapse_whitespace(text: str) -> str:
    return re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", text)).strip()


def split_sections(text: str) -> list[dict[str, Any]]:
    lines = [line.rstrip() for line in text.splitlines()]
    sections: list[dict[str, Any]] = []
    current_title = "Introduction"
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines
        body = "\n".join(current_lines).strip()
        if body:
            sections.append({"title": current_title, "text": body})
        current_lines = []

    for line in lines:
        if not line.strip():
            current_lines.append("")
            continue
        if _is_heading(line):
            flush()
            current_title = _normalize_heading(line)
            continue
        current_lines.append(line)
    flush()
    if not sections and text.strip():
        sections.append({"title": "Document", "text": text.strip()})
    return sections


def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()) * 4 // 3)


def dedupe_strings(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        normalized = value.strip()
        if not normalized:
            continue
        key = normalized.casefold()
        if key in seen:
            continue
        seen.add(key)
        result.append(normalized)
    return result


def dedupe_faq_items(items: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[tuple[str, str]] = set()
    result: list[dict[str, str]] = []
    for item in items:
        question = item.get("question", "").strip()
        answer = item.get("answer", "").strip()
        if not question or not answer:
            continue
        key = (question.casefold(), answer.casefold())
        if key in seen:
            continue
        seen.add(key)
        result.append({"question": question, "answer": answer})
    return result


def parse_json_response(raw: str) -> dict[str, Any]:
    candidate = raw.strip()
    if candidate.startswith("```"):
        candidate = re.sub(r"^```(?:json)?\s*", "", candidate)
        candidate = re.sub(r"\s*```$", "", candidate)
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found in model response.")
    return json.loads(candidate[start : end + 1])


def words(text: str) -> list[str]:
    return re.findall(r"\S+", text)


def _is_heading(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("#") or bool(re.match(r"^[A-Z][A-Z0-9 \-]{3,}$", stripped))


def _normalize_heading(line: str) -> str:
    return line.strip().lstrip("#").strip() or "Section"
