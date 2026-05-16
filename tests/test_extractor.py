"""Extractor 单元测试。"""

import pytest

from config.settings import DocumentSchema, FieldSchema
from core.extractor import Extractor


class TestExtractor:
    def test_extract_contract_fields(self):
        schema = DocumentSchema(
            name="合同",
            fields=[
                FieldSchema(name="contract_no", pattern=r"合同编号[:：]\s*(\S+)", required=True),
                FieldSchema(name="amount", pattern=r"金额[:：]\s*([\d,.]+)", type="float", required=True),
            ],
        )
        extractor = Extractor(schema)
        text = "合同编号：CT-2024-001\n\n合同金额：100,000.00元"
        result = extractor.extract(text)

        assert result.matched_fields == 2
        assert result.data["contract_no"] == "CT-2024-001"
        assert result.data["amount"] == 100000.0

    def test_extract_missing_required_field(self):
        schema = DocumentSchema(
            name="合同",
            fields=[
                FieldSchema(name="contract_no", pattern=r"合同编号[:：]\s*(\w+)", required=True),
                FieldSchema(name="party_a", pattern=r"甲方[:：]\s*(.+)", required=True),
            ],
        )
        extractor = Extractor(schema)
        text = "合同编号：CT-001"
        result = extractor.extract(text)

        assert result.matched_fields == 1
        assert "party_a" not in result.data
        assert any("party_a" in e for e in result.errors)

    def test_invalid_regex_raises(self):
        schema = DocumentSchema(
            name="test",
            fields=[FieldSchema(name="bad", pattern=r"(?<invalid)", required=False)],
        )
        with pytest.raises(ValueError):
            Extractor(schema)

    def test_cast_types(self):
        schema = DocumentSchema(
            name="test",
            fields=[
                FieldSchema(name="count", pattern=r"数量[:：]\s*(\d+)", type="int", required=True),
                FieldSchema(name="flag", pattern=r"是否[:：]\s*(\w+)", type="bool", required=True),
            ],
        )
        extractor = Extractor(schema)
        text = "数量：42\n是否：是"
        result = extractor.extract(text)

        assert result.data["count"] == 42
        assert isinstance(result.data["count"], int)
        assert result.data["flag"] is True
