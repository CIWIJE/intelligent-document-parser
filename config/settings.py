"""配置加载与管理。

将 YAML 配置文件映射为 Pydantic dataclass，提供类型安全的运行时访问。
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import yaml
from pydantic import BaseModel, Field, field_validator


class FieldSchema(BaseModel):
    """单个解析字段的 Schema 定义。"""

    name: str = Field(..., description="字段标识名")
    description: str = Field(default="", description="字段中文说明")
    pattern: str = Field(..., description="提取正则表达式")
    type: str = Field(default="str", description="字段类型: str|int|float|bool")
    required: bool = Field(default=False, description="是否必填")

    @field_validator("type")
    @classmethod
    def _validate_type(cls, v: str) -> str:
        allowed = {"str", "int", "float", "bool"}
        if v not in allowed:
            raise ValueError(f"type must be one of {allowed}, got {v}")
        return v


class DocumentSchema(BaseModel):
    """文档类型的 Schema 定义。"""

    name: str = Field(..., description="文档类型中文名")
    fields: List[FieldSchema] = Field(default_factory=list, description="字段列表")


class AppConfig(BaseModel):
    """应用顶层配置。"""

    schema: dict[str, DocumentSchema] = Field(default_factory=dict, description="文档类型映射")

    @classmethod
    def from_yaml(cls, path: str | Path) -> "AppConfig":
        """从 YAML 文件加载配置。

        Args:
            path: YAML 配置文件路径。

        Returns:
            解析后的 ``AppConfig`` 实例。
        """
        with open(path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        return cls.model_validate(raw)

    def get_schema(self, doc_type: str) -> Optional[DocumentSchema]:
        """按文档类型获取 Schema。

        Args:
            doc_type: 文档类型键名，如 ``contract``。

        Returns:
            对应的 ``DocumentSchema``，不存在时返回 ``None``。
        """
        return self.schema.get(doc_type)
