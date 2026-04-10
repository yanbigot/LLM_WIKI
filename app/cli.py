from __future__ import annotations

import argparse
import os
from pathlib import Path

from app.config import load_config
from app.llm.mock_backend import MockBackend
from app.llm.ollama_backend import OllamaBackend
from app.llm.openai_backend import OpenAIBackend
from app.pipeline.chunk import chunk_documents
from app.pipeline.classify import classify_documents
from app.pipeline.compile import compile_documents
from app.pipeline.consolidate import consolidate_task
from app.pipeline.export import export_task
from app.pipeline.ingest import ingest_directory
from app.pipeline.normalize import normalize_documents
from app.registry.prompt_packs import PromptPackRegistry
from app.registry.schema_registry import SchemaRegistry
from app.registry.source_profiles import SourceProfileRegistry


def run_ingest(args: argparse.Namespace) -> None:
    config = load_config()
    input_dir = Path(args.input).resolve()
    ingest_directory(input_dir, config.paths.ingested_dir)


def run_normalize(args: argparse.Namespace) -> None:
    config = load_config()
    normalize_documents(config.paths.ingested_dir, config.paths.normalized_dir)


def run_classify(args: argparse.Namespace) -> None:
    config = load_config()
    classify_documents(config.paths.normalized_dir, profile_override=args.profile_override)


def run_chunk(args: argparse.Namespace) -> None:
    config = load_config()
    profile_registry = SourceProfileRegistry(config.paths.profiles_dir)
    chunk_documents(config.paths.normalized_dir, config.paths.chunks_dir, profile_registry)


def run_compile(args: argparse.Namespace) -> None:
    config = _load_runtime_config()
    profile_registry = SourceProfileRegistry(config.paths.profiles_dir)
    prompt_registry = PromptPackRegistry(config.paths.prompts_dir)
    schema_registry = SchemaRegistry(config.paths.schemas_dir)
    backend = build_backend(args.backend, config)
    compile_documents(
        chunks_dir=config.paths.chunks_dir,
        normalized_dir=config.paths.normalized_dir,
        compiled_dir=config.paths.compiled_dir,
        validated_dir=config.paths.validated_dir,
        reports_dir=config.paths.reports_dir,
        task=args.task,
        llm_backend=backend,
        source_profiles=profile_registry,
        prompt_packs=prompt_registry,
        schema_registry=schema_registry,
        prompt_pack_override=args.prompt_pack,
        doc_id=args.doc_id,
        limit=args.limit,
        dry_run=args.dry_run,
    )


def run_consolidate(args: argparse.Namespace) -> None:
    config = load_config()
    consolidate_task(config.paths.validated_dir / args.task, config.paths.consolidated_dir, args.task)


def run_export(args: argparse.Namespace) -> None:
    config = load_config()
    export_task(config.paths.consolidated_dir, config.paths.exports_dir, args.task, args.format)


def run_end_to_end(args: argparse.Namespace) -> None:
    run_ingest(args)
    run_normalize(argparse.Namespace())
    run_classify(argparse.Namespace(profile_override=args.profile_override))
    run_chunk(argparse.Namespace())
    run_compile(
        argparse.Namespace(
            task=args.task,
            backend=args.backend,
            prompt_pack=args.prompt_pack,
            doc_id=args.doc_id,
            limit=args.limit,
            dry_run=args.dry_run,
        )
    )
    run_consolidate(argparse.Namespace(task=args.task))


def build_backend(name: str, config):
    if name == "mock":
        return MockBackend()
    if name == "ollama":
        return OllamaBackend(config)
    if name == "openai":
        return OpenAIBackend(config)
    raise ValueError(f"Unsupported backend: {name}")


def _load_runtime_config():
    config = load_config()
    config.openai_api_key = os.getenv("OPENAI_API_KEY")
    if os.getenv("OPENAI_BASE_URL"):
        config.openai_base_url = os.environ["OPENAI_BASE_URL"]
    if os.getenv("OPENAI_MODEL"):
        config.openai_model = os.environ["OPENAI_MODEL"]
    if os.getenv("OLLAMA_BASE_URL"):
        config.ollama_base_url = os.environ["OLLAMA_BASE_URL"]
    if os.getenv("OLLAMA_MODEL"):
        config.ollama_model = os.environ["OLLAMA_MODEL"]
    return config
