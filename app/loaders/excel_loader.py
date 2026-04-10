from __future__ import annotations

from pathlib import Path

from app.loaders.base import BaseLoader
from app.loaders.csv_loader import infer_document_role
from app.models.document import Document
from app.utils.ids import make_doc_id


class ExcelLoader(BaseLoader):
    def supports(self, path: Path) -> bool:
        return path.suffix.lower() == ".xlsx"

    def load(self, path: Path) -> Document:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError("Excel support requires the 'openpyxl' package.") from exc
        workbook = load_workbook(path, read_only=True, data_only=True)
        sheet_texts = []
        sheet_names = []
        total_rows = 0
        for sheet in workbook.worksheets:
            sheet_names.append(sheet.title)
            rows = [[_cell_to_text(value) for value in row] for row in sheet.iter_rows(values_only=True)]
            rows = [row for row in rows if any(cell for cell in row)]
            if not rows:
                continue
            total_rows += max(0, len(rows) - 1)
            rendered_rows = []
            header = rows[0]
            for index, row in enumerate(rows[1:], start=1):
                pairs = [f"{column}: {value}" for column, value in zip(header, row) if value]
                rendered_rows.append(f"Sheet {sheet.title} Row {index}\n" + "\n".join(pairs))
            if rendered_rows:
                sheet_texts.append("\n\n".join(rendered_rows))
        return Document(
            doc_id=make_doc_id(path),
            source_path=str(path.resolve()),
            source_type="xlsx",
            title=path.stem,
            raw_text="\n\n".join(sheet_texts),
            metadata={
                "suffix": path.suffix.lower(),
                "sheet_names": sheet_names,
                "row_count": total_rows,
                "document_role": infer_document_role(path),
            },
        )


def _cell_to_text(value: object) -> str:
    return "" if value is None else str(value).strip()
