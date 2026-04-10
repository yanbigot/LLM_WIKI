from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any, Optional

from app.llm.base import LLMBackend
from app.models.artifacts import CompilationResult
from app.models.chunk import Chunk
from app.pipeline.repair import repair_failed_result
from app.pipeline.validate import BaseValidator
from app.registry.prompt_packs import PromptPackRegistry
from app.registry.schema_registry import SchemaRegistry
from app.registry.source_profiles import SourceProfileRegistry
from app.utils.io import list_json_files, load_json, save_json
from app.utils.text import parse_json_response
from app.utils.timestamps import utc_now_iso


def compile_chunk(
    *,
    chunk: Chunk,
    task: str,
    title: Optional[str],
    prompt_pack: dict[str, Any],
    schema_name: str,
    llm_backend: LLMBackend,
    schema_registry: SchemaRegistry,
    allow_repair: bool = True,
) -> CompilationResult:
    system_prompt = prompt_pack["system_prompt"]
    user_prompt = prompt_pack["user_template"].format(
        title=title or chunk.doc_id,
        profile_id=chunk.profile_id,
        section_title=chunk.section_title or "",
        position=chunk.position,
        chunk_text=chunk.text,
    )
    raw = llm_backend.generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        options=prompt_pack.get("model_hint", {}),
    )
    warnings: list[str] = []
    repaired_output: Optional[dict[str, Any]] = None
    try:
        parsed = parse_json_response(raw)
    except Exception as exc:
        parsed = {}
        warnings.append(str(exc))
    schema_model = schema_registry.get_model(schema_name)
    validator = BaseValidator(schema_model)
    validation_passed, validation_warnings = validator.validate(parsed)
    warnings.extend(validation_warnings)
    if not validation_passed and allow_repair:
        try:
            repaired_output = repair_failed_result(
                result_payload=parsed,
                schema_name=schema_name,
                llm_backend=llm_backend,
                schema_registry=schema_registry,
            )
            validation_passed = True
            warnings.append("repaired")
        except Exception as exc:
            warnings.append(f"repair_failed: {exc}")
    return CompilationResult(
        chunk_id=chunk.chunk_id,
        doc_id=chunk.doc_id,
        task=task,
        profile_id=chunk.profile_id,
        prompt_pack_id=prompt_pack["id"],
        schema_name=schema_name,
        model_name=llm_backend.__class__.__name__,
        rendered_prompt={"system_prompt": system_prompt, "user_prompt": user_prompt},
        raw_response_text=raw,
        parsed_output=parsed,
        repaired_output=repaired_output,
        validation_passed=validation_passed,
        warnings=warnings,
        metadata={"timestamp": utc_now_iso(), "schema_path": str(schema_registry.get_schema_path(schema_name))},
    )


def compile_documents(
    *,
    chunks_dir: Path,
    normalized_dir: Path,
    compiled_dir: Path,
    validated_dir: Path,
    reports_dir: Path,
    task: str,
    llm_backend: LLMBackend,
    source_profiles: SourceProfileRegistry,
    prompt_packs: PromptPackRegistry,
    schema_registry: SchemaRegistry,
    prompt_pack_override: Optional[str] = None,
    doc_id: Optional[str] = None,
    limit: Optional[int] = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    report = {
        "task": task,
        "documents": 0,
        "chunks": 0,
        "successes": 0,
        "failures": 0,
        "repairs": 0,
        "profile_distribution": {},
        "task_distribution": {task: 0},
    }
    warnings_report = {
        "missing_fields": [],
        "empty_outputs": [],
        "low_confidence_profiles": [],
        "chunk_size_issues": [],
    }
    processed = 0
    profile_counter: Counter[str] = Counter()
    for chunk_file in list_json_files(chunks_dir):
        payload = load_json(chunk_file)
        current_doc_id = payload["doc_id"]
        if doc_id and current_doc_id != doc_id:
            continue
        report["documents"] += 1
        normalized_payload = load_json(normalized_dir / f"{current_doc_id}.json")
        title = normalized_payload.get("title")
        profile = source_profiles.get(payload["profile_id"])
        prompt_pack = prompt_packs.resolve_for(task=task, profile=profile, override=prompt_pack_override)
        schema_name = profile.get("default_schema_by_task", {}).get(task, prompt_pack["output_schema"])
        if payload["profile_id"] == "unknown_generic":
            warnings_report["low_confidence_profiles"].append(current_doc_id)
        for chunk_payload in payload["chunks"]:
            if limit is not None and processed >= limit:
                break
            chunk = Chunk.model_validate(chunk_payload)
            profile_counter[chunk.profile_id] += 1
            report["chunks"] += 1
            report["task_distribution"][task] += 1
            word_count = len(chunk.text.split())
            if word_count < 40 or word_count > 650:
                warnings_report["chunk_size_issues"].append(chunk.chunk_id)
            if dry_run:
                processed += 1
                continue
            result = compile_chunk(
                chunk=chunk,
                task=task,
                title=title,
                prompt_pack=prompt_pack,
                schema_name=schema_name,
                llm_backend=llm_backend,
                schema_registry=schema_registry,
            )
            save_json(compiled_dir / task / f"{chunk.chunk_id}.json", result.model_dump())
            save_json(
                validated_dir / task / f"{chunk.chunk_id}.json",
                {
                    "chunk_id": chunk.chunk_id,
                    "doc_id": chunk.doc_id,
                    "task": task,
                    "validation_passed": result.validation_passed,
                    "final_output": result.repaired_output or result.parsed_output,
                    "warnings": result.warnings,
                },
            )
            if result.validation_passed:
                report["successes"] += 1
            else:
                report["failures"] += 1
            if result.repaired_output is not None:
                report["repairs"] += 1
            if not (result.repaired_output or result.parsed_output):
                warnings_report["empty_outputs"].append(chunk.chunk_id)
            if result.warnings:
                warnings_report["missing_fields"].append({chunk.chunk_id: result.warnings})
            processed += 1
        if limit is not None and processed >= limit:
            break
    report["profile_distribution"] = dict(profile_counter)
    save_json(reports_dir / "compilation_report.json", report)
    save_json(reports_dir / "warnings_report.json", warnings_report)
    return report
