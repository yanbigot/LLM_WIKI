from __future__ import annotations

from pathlib import Path

from app.utils.io import list_json_files, load_json, save_json


class JSONExporter:
    def export(self, consolidated_task_dir: Path, export_dir: Path) -> list[str]:
        exported: list[str] = []
        for json_file in list_json_files(consolidated_task_dir):
            payload = load_json(json_file)
            destination = export_dir / json_file.name
            save_json(destination, payload)
            exported.append(destination.name)
        return exported
