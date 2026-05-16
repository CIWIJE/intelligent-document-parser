"""字段提取引擎。

基于 Schema 定义的正则规则，从清洗后的文本块中提取结构化字段，并通过 Pydantic 进行运行时校验。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ValidationError, create_model

from config.settings import DocumentSchema, FieldSchema
from parsers.text_parser import clean_text, split_into_blocks
from utils.logger import get_logger

logger = get_logger(__name__)


class ExtractionResult(BaseModel):
    """单次提取的结果容器。"""

    doc_type: str
    data: dict[str, Any]
    matched_fields: int
    total_fields: int
    errors: list[str] = []


class Extractor:
    """文档字段提取器。

    根据 ``DocumentSchema`` 中定义的规则，对输入文本执行正则匹配，
    并自动完成类型转换与必填校验。
    """

    def __init__(self, schema: DocumentSchema) -> None:
        """初始化提取器。

        Args:
            schema: 文档类型的 Schema 定义。
        """
        self.schema = schema
        self._compiled: dict[str, re.Pattern] = {}
        for f in schema.fields:
            try:
                self._compiled[f.name] = re.compile(f.pattern, re.MULTILINE)
            except re.error as exc:
                logger.error("invalid_regex", field=f.name, pattern=f.pattern, error=str(exc))
                raise ValueError(f"Invalid regex for field {f.name}: {exc}") from exc

    def _cast(self, value: str, field_schema: FieldSchema) -> Any:
        """将字符串原始值按 Schema 类型转换。"""
        type_map = {
            "str": str,
            "int": int,
            "float": float,
            "bool": lambda x: x.lower() in ("true", "1", "yes", "是"),
        }
        caster = type_map.get(field_schema.type, str)
        # 先去除中文逗号与货币符号干扰
        cleaned = value.replace(",", "").replace("，", "").replace("¥", "").replace("￥", "").strip()
        return caster(cleaned)

    def extract(self, text: str) -> ExtractionResult:
        """从文本中提取字段。

        Args:
            text: 原始文档文本。

        Returns:
            包含提取数据与元信息的 ``ExtractionResult``。
        """
        text = clean_text(text)
        blocks = split_into_blocks(text)
        full_text = "\n".join(blocks)

        data: dict[str, Any] = {}
        errors: list[str] = []
        matched = 0

        for field_schema in self.schema.fields:
            pattern = self._compiled.get(field_schema.name)
            if pattern is None:
                continue

            m = pattern.search(full_text)
            if m:
                try:
                    raw_value = m.group(1).strip()
                    data[field_schema.name] = self._cast(raw_value, field_schema)
                    matched += 1
                except (ValueError, IndexError) as exc:
                    errors.append(f"Field '{field_schema.name}' match failed: {exc}")
                    if field_schema.required:
                        logger.warning("required_field_cast_failed", field=field_schema.name)
            else:
                if field_schema.required:
                    errors.append(f"Required field '{field_schema.name}' not found")

        return ExtractionResult(
            doc_type=self.schema.name,
            data=data,
            matched_fields=matched,
            total_fields=len(self.schema.fields),
            errors=errors,
        )
