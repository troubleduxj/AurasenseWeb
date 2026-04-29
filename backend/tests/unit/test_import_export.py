"""Unit tests for the import / export engine."""

from io import BytesIO

import pytest

from app.platform.import_export import ExportEngine, ImportEngine, ImportRow


class TestImportEngine:
    # ------------------------------------------------------------------
    # CSV
    # ------------------------------------------------------------------

    def test_parse_csv_with_headers(self) -> None:
        raw = b"name,age\nAlice,30\nBob,25\n"
        result = ImportEngine.parse_csv(raw)
        assert result.total == 2
        assert result.rows[0].data == {"name": "Alice", "age": "30"}
        assert result.rows[1].data == {"name": "Bob", "age": "25"}

    def test_parse_csv_with_explicit_columns(self) -> None:
        raw = b"Alice,30\nBob,25\n"
        result = ImportEngine.parse_csv(raw, columns=["name", "age"])
        assert result.total == 2
        assert result.rows[0].data == {"name": "Alice", "age": "30"}

    def test_parse_csv_with_validators(self) -> None:
        def _age_validator(value):
            if not isinstance(value, str) or not value.isdigit():
                raise ValueError("age must be numeric")

        raw = b"name,age\nAlice,30\nBob,xx\n"
        result = ImportEngine.parse_csv(raw, validators={"age": _age_validator})
        assert result.valid == 1
        assert result.invalid == 1
        assert "age must be numeric" in result.rows[1].errors[0]

    # ------------------------------------------------------------------
    # Excel
    # ------------------------------------------------------------------

    def test_parse_excel_roundtrip(self) -> None:
        xlsx = ExportEngine.export_excel(
            rows=[{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}],
            columns=["name", "age"],
        )
        result = ImportEngine.parse_excel(xlsx, columns=["name", "age"])
        assert result.total == 2
        assert result.rows[0].data["name"] == "Alice"
        assert result.rows[1].data["name"] == "Bob"

    def test_parse_excel_empty_file(self) -> None:
        xlsx = ExportEngine.export_excel(rows=[], columns=["name"])
        result = ImportEngine.parse_excel(xlsx, columns=["name"])
        assert result.total == 0


class TestExportEngine:
    # ------------------------------------------------------------------
    # CSV
    # ------------------------------------------------------------------

    def test_export_csv_basic(self) -> None:
        rows = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]
        data = ExportEngine.export_csv(rows, columns=["name", "age"])
        text = data.decode("utf-8-sig")
        assert "name,age" in text
        assert "Alice,30" in text
        assert "Bob,25" in text

    def test_export_csv_with_headers(self) -> None:
        rows = [{"name": "Alice"}]
        data = ExportEngine.export_csv(rows, columns=["name"], headers={"name": "姓名"})
        text = data.decode("utf-8-sig")
        assert "姓名" in text

    # ------------------------------------------------------------------
    # Excel
    # ------------------------------------------------------------------

    def test_export_excel_basic(self) -> None:
        rows = [{"name": "Alice", "age": 30}]
        data = ExportEngine.export_excel(rows, columns=["name", "age"])
        assert data.startswith(b"PK")  # zip / xlsx magic

    def test_export_excel_with_headers(self) -> None:
        rows = [{"name": "Alice"}]
        data = ExportEngine.export_excel(
            rows, columns=["name"], headers={"name": "姓名"}
        )
        result = ImportEngine.parse_excel(data, columns=["name"])
        assert result.rows[0].data["name"] == "Alice"
