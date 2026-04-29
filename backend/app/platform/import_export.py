"""Import / Export engine for tabular data (CSV / Excel).

The engine is intentionally lightweight – it uses the standard-library
:mod:`csv` module and optionally ``openpyxl`` for ``.xlsx`` files so that
heavy dependencies such as *pandas* are not required.

Typical usage::

    # Import
    rows, errors = ImportEngine.parse_csv(raw_bytes, columns=["name","age"])

    # Export
    xlsx_bytes = ExportEngine.export_excel(
        rows=[{"name": "Alice", "age": 30}],
        columns=["name", "age"],
        headers={"name": "姓名", "age": "年龄"},
    )
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class ImportRow:
    """A single imported row with its source line number."""

    line_no: int
    data: dict[str, Any]
    errors: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not self.errors


@dataclass
class ImportResult:
    """Outcome of parsing an import file."""

    rows: list[ImportRow]
    total: int
    valid: int
    invalid: int

    @property
    def errors(self) -> list[tuple[int, list[str]]]:
        """Return ``(line_no, error_messages)`` for every invalid row."""
        return [(r.line_no, r.errors) for r in self.rows if not r.is_valid]


class ImportEngine:
    """Parse CSV / Excel uploads into structured ``ImportRow`` objects."""

    @staticmethod
    def parse_csv(
        data: bytes,
        *,
        columns: list[str] | None = None,
        encoding: str = "utf-8-sig",
        delimiter: str = ",",
        validators: dict[str, Callable[[Any], None]] | None = None,
    ) -> ImportResult:
        """Parse a CSV byte string.

        Parameters
        ----------
        data:
            Raw CSV file contents.
        columns:
            Expected column keys.  If ``None``, the first row is treated as
            headers and used as keys.
        encoding:
            Text encoding (default ``utf-8-sig`` strips the BOM).
        delimiter:
            CSV field separator.
        validators:
            Mapping of column name → callable that raises ``ValidationError``
            on invalid values.
        """
        text = data.decode(encoding)
        reader = csv.DictReader(
            io.StringIO(text), fieldnames=columns, delimiter=delimiter
        )
        rows: list[ImportRow] = []
        line_no = 1  # DictReader auto-skips header when fieldnames=None

        for raw in reader:
            if raw is None:
                continue
            line_no += 1
            # strip whitespace & filter empty keys
            clean: dict[str, Any] = {
                k.strip(): (v.strip() if isinstance(v, str) else v)
                for k, v in raw.items()
                if k is not None
            }
            row = ImportRow(line_no=line_no, data=clean)
            if validators:
                for col_name, validator in validators.items():
                    try:
                        validator(clean.get(col_name))
                    except Exception as exc:  # noqa: BLE001
                        row.errors.append(f"{col_name}: {exc}")
            rows.append(row)

        valid = sum(1 for r in rows if r.is_valid)
        return ImportResult(
            rows=rows, total=len(rows), valid=valid, invalid=len(rows) - valid
        )

    @staticmethod
    def parse_excel(
        data: bytes,
        *,
        columns: list[str] | None = None,
        sheet_index: int = 0,
        validators: dict[str, Callable[[Any], None]] | None = None,
    ) -> ImportResult:
        """Parse an Excel ``.xlsx`` byte string.

        Parameters match :meth:`parse_csv` where applicable.
        """
        try:
            import openpyxl
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("openpyxl is required for Excel parsing") from exc

        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        try:
            sheets = wb.worksheets
            if sheet_index >= len(sheets):
                raise ValueError("Sheet index out of range")
            ws = sheets[sheet_index]

            rows: list[ImportRow] = []
            iter_rows = ws.iter_rows(values_only=True)
            header = next(iter_rows, None)
            if header is None:
                return ImportResult(rows=[], total=0, valid=0, invalid=0)

            keys = (
                list(columns)
                if columns
                else [str(h) if h is not None else "" for h in header]
            )
            for line_no, row_values in enumerate(iter_rows, start=2):
                # Pad / truncate to match key count
                values = list(row_values) + [None] * (len(keys) - len(row_values))
                values = values[: len(keys)]
                clean: dict[str, Any] = {
                    k: (v if v is not None else "") for k, v in zip(keys, values) if k
                }
                row = ImportRow(line_no=line_no, data=clean)
                if validators:
                    for col_name, validator in validators.items():
                        try:
                            validator(clean.get(col_name))
                        except Exception as exc:  # noqa: BLE001
                            row.errors.append(f"{col_name}: {exc}")
                rows.append(row)

            valid = sum(1 for r in rows if r.is_valid)
            return ImportResult(
                rows=rows, total=len(rows), valid=valid, invalid=len(rows) - valid
            )
        finally:
            wb.close()


class ExportEngine:
    """Export tabular data to CSV / Excel."""

    @staticmethod
    def export_csv(
        rows: list[dict[str, Any]],
        *,
        columns: list[str],
        headers: dict[str, str] | None = None,
        delimiter: str = ",",
    ) -> bytes:
        """Export rows to a CSV byte string.

        Parameters
        ----------
        rows:
            List of data dictionaries.
        columns:
            Ordered list of column keys to include.
        headers:
            Optional mapping of key → display header.  Falls back to the key.
        delimiter:
            CSV field separator.
        """
        out = io.StringIO()
        writer = csv.writer(out, delimiter=delimiter)
        display_headers = [headers.get(c, c) if headers else c for c in columns]
        writer.writerow(display_headers)
        for row in rows:
            writer.writerow([row.get(c, "") for c in columns])
        return out.getvalue().encode("utf-8-sig")

    @staticmethod
    def export_excel(
        rows: list[dict[str, Any]],
        *,
        columns: list[str],
        headers: dict[str, str] | None = None,
        sheet_name: str = "Sheet1",
    ) -> bytes:
        """Export rows to an ``.xlsx`` byte string.

        Parameters match :meth:`export_csv` where applicable.
        """
        try:
            import openpyxl
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("openpyxl is required for Excel export") from exc

        wb = openpyxl.Workbook(write_only=True)
        ws = wb.create_sheet(title=sheet_name)
        display_headers = [headers.get(c, c) if headers else c for c in columns]
        ws.append(display_headers)
        for row in rows:
            ws.append([row.get(c, "") for c in columns])

        buf = io.BytesIO()
        wb.save(buf)
        wb.close()
        return buf.getvalue()
