from __future__ import annotations

from pathlib import Path

from app.utils.io import list_json_files, load_json, save_text


class MarkdownExporter:
    def export(self, consolidated_task_dir: Path, export_dir: Path) -> list[str]:
        exported: list[str] = []
        for json_file in list_json_files(consolidated_task_dir):
            if json_file.name == "corpus_summary.json":
                continue
            payload = load_json(json_file)
            lines = [f"# {payload['doc_id']}", ""]
            for summary in payload.get("summary", []):
                lines.append(summary)
                lines.append("")
            if payload.get("rules"):
                lines.append("## Rules")
                lines.extend(f"- {item}" for item in payload["rules"])
                lines.append("")
            if payload.get("concepts"):
                lines.append("## Concepts")
                lines.extend(f"- {item}" for item in payload["concepts"])
                lines.append("")
            if payload.get("faq_items"):
                lines.append("## FAQ")
                for item in payload["faq_items"]:
                    lines.append(f"### {item['question']}")
                    lines.append(item["answer"])
                    lines.append("")
            destination = export_dir / f"{payload['doc_id']}.md"
            save_text(destination, "\n".join(lines).strip() + "\n")
            exported.append(destination.name)
        return exported
