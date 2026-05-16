"""多格式导出器。

将 ``ExtractionResult`` 序列化为 JSON、CSV 等下游系统可直接消费的格式。
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import List, Optional, Protocol

from core.extractor import ExtractionResult
from utils.logger import get_logger

logger = get_logger(__name__)


class Exporter(Protocol):
    """导出器协议。"""

    def export(self, results: List[ExtractionResult], destination: Optional[str] = None) -> str:
        """导出提取结果。

        Args:
            results: 提取结果列表。
            destination: 输出文件路径，为 ``None`` 时返回字符串内容。

        Returns:
            序列化后的内容字符串。
        """
        ...


class JsonExporter:
    """JSON 格式导出器。"""

    def export(self, results: List[ExtractionResult], destination: Optional[str] = None) -> str:
        """导出为 JSON 字符串，支持中文与缩进。"""
        payload = [r.model_dump() for r in results]
        content = json.dumps(payload, ensure_ascii=False, indent=2)
        if destination:
            Path(destination).write_text(content, encoding="utf-8")
            logger.info("json_exported", path=destination, records=len(results))
        return content


class CsvExporter:
    """CSV 格式导出器。

    要求所有结果具有相同的字段集合，取第一条数据的 keys 作为表头。
    """

    def export(self, results: List[ExtractionResult], destination: Optional[str] = None) -> str:
        """导出为 CSV 字符串。"""
        if not results:
            return ""

        fieldnames = list(results[0].data.keys())
        import io

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(r.data)
        content = output.getvalue()

        if destination:
            Path(destination).write_text(content, encoding="utf-8-sig")
            logger.info("csv_exported", path=destination, records=len(results))
        return content


class StdoutExporter:
    """标准输出导出器（ human-readable ）。"""

    def export(self, results: List[ExtractionResult], destination: Optional[str] = None) -> str:
        """以格式化文本输出到 stdout。"""
        lines: list[str] = []
        for idx, r in enumerate(results, 1):
            lines.append(f"--- Record {idx} ({r.doc_type}) ---")
            for k, v in r.data.items():
                lines.append(f"  {k}: {v}")
            lines.append(f"  [matched {r.matched_fields}/{r.total_fields}]")
            if r.errors:
                lines.append(f"  errors: {', '.join(r.errors)}")
            lines.append("")
        content = "\n".join(lines)
        sys.stdout.write(content)
        return content


class ExportRegistry:
    """导出器注册表。"""

    def __init__(self) -> None:
        self._exporters: dict[str, Exporter] = {
            "json": JsonExporter(),
            "csv": CsvExporter(),
            "stdout": StdoutExporter(),
        }

    def get(self, fmt: str) -> Exporter:
        """按格式名获取导出器。

        Args:
            fmt: 格式标识，如 ``json``、``csv``、``stdout``。

        Returns:
            对应的导出器实例。

        Raises:
            ValueError: 格式不支持时抛出。
        """
        exporter = self._exporters.get(fmt)
        if exporter is None:
            raise ValueError(f"Unsupported export format: {fmt}")
        return exporter
