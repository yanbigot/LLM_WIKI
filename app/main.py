from __future__ import annotations

import argparse

from app.cli import (
    run_chunk,
    run_classify,
    run_compile,
    run_consolidate,
    run_end_to_end,
    run_export,
    run_ingest,
    run_normalize,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Knowledge structuring batch compiler")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest")
    ingest.add_argument("--input", required=True)

    sub.add_parser("normalize")

    classify = sub.add_parser("classify")
    classify.add_argument("--profile-override")

    sub.add_parser("chunk")

    compile_cmd = sub.add_parser("compile")
    compile_cmd.add_argument("--task", required=True)
    compile_cmd.add_argument("--backend", required=True, choices=["openai", "ollama", "mock"])
    compile_cmd.add_argument("--prompt-pack")
    compile_cmd.add_argument("--doc-id")
    compile_cmd.add_argument("--limit", type=int)
    compile_cmd.add_argument("--dry-run", action="store_true")

    consolidate = sub.add_parser("consolidate")
    consolidate.add_argument("--task", required=True)

    export = sub.add_parser("export")
    export.add_argument("--task", required=True)
    export.add_argument("--format", required=True, choices=["json", "markdown", "faq_markdown"])

    run = sub.add_parser("run")
    run.add_argument("--input", required=True)
    run.add_argument("--task", required=True)
    run.add_argument("--backend", required=True, choices=["openai", "ollama", "mock"])
    run.add_argument("--profile-override")
    run.add_argument("--prompt-pack")
    run.add_argument("--doc-id")
    run.add_argument("--limit", type=int)
    run.add_argument("--dry-run", action="store_true")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "ingest":
        run_ingest(args)
    elif args.command == "normalize":
        run_normalize(args)
    elif args.command == "classify":
        run_classify(args)
    elif args.command == "chunk":
        run_chunk(args)
    elif args.command == "compile":
        run_compile(args)
    elif args.command == "consolidate":
        run_consolidate(args)
    elif args.command == "export":
        run_export(args)
    elif args.command == "run":
        run_end_to_end(args)


if __name__ == "__main__":
    main()
