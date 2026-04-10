from __future__ import annotations

from pathlib import Path

from app.exporters.faq_exporter import FAQExporter
from app.exporters.json_exporter import JSONExporter
from app.exporters.markdown_exporter import MarkdownExporter


def export_task(consolidated_dir: Path, exports_dir: Path, task: str, export_format: str) -> list[str]:
    task_input_dir = consolidated_dir / task
    task_output_dir = exports_dir / task / export_format
    exporters = {
        "json": JSONExporter(),
        "markdown": MarkdownExporter(),
        "faq_markdown": FAQExporter(),
    }
    try:
        exporter = exporters[export_format]
    except KeyError as exc:
        raise ValueError(f"Unsupported export format: {export_format}") from exc
    return exporter.export(task_input_dir, task_output_dir)
