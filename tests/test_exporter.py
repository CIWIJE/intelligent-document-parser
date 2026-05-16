"""Exporter 单元测试。"""

import json

import pytest

from core.extractor import ExtractionResult
from core.exporter import CsvExporter, JsonExporter, StdoutExporter


class TestJsonExporter:
    def test_export_single_result(self, tmp_path):
        exporter = JsonExporter()
        result = ExtractionResult(
            doc_type="contract",
            data={"contract_no": "CT-001", "amount": 5000.0},
            matched_fields=2,
            total_fields=2,
        )
        out = tmp_path / "out.json"
        content = exporter.export([result], destination=str(out))

        assert out.exists()
        parsed = json.loads(out.read_text(encoding="utf-8"))
        assert parsed[0]["data"]["contract_no"] == "CT-001"
        assert parsed[0]["data"]["amount"] == 5000.0

    def test_export_empty_list(self):
        exporter = JsonExporter()
        content = exporter.export([])
        assert json.loads(content) == []


class TestCsvExporter:
    def test_export_results(self, tmp_path):
        exporter = CsvExporter()
        results = [
            ExtractionResult(doc_type="c", data={"a": "1", "b": "2"}, matched_fields=2, total_fields=2),
            ExtractionResult(doc_type="c", data={"a": "3", "b": "4"}, matched_fields=2, total_fields=2),
        ]
        out = tmp_path / "out.csv"
        content = exporter.export(results, destination=str(out))
        assert "a,b" in content
        assert out.exists()

    def test_export_empty_raises_nothing(self):
        exporter = CsvExporter()
        content = exporter.export([])
        assert content == ""


class TestStdoutExporter:
    def test_export_outputs_text(self, capsys):
        exporter = StdoutExporter()
        result = ExtractionResult(
            doc_type="contract",
            data={"x": "y"},
            matched_fields=1,
            total_fields=1,
        )
        exporter.export([result])
        captured = capsys.readouterr()
        assert "Record 1" in captured.out
        assert "x: y" in captured.out
