"""文本块清洗与分割工具。

提供原始文本的清洗、分段与基础预处理功能，为上层提取引擎提供标准化输入。
"""

import re
from typing import List


def clean_text(text: str) -> str:
    """清洗原始文本。

    去除多余空白、特殊控制字符，统一换行符。

    Args:
        text: 原始输入文本。

    Returns:
        清洗后的文本。
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_into_blocks(text: str, min_length: int = 10) -> List[str]:
    """将长文本按段落分割为文本块列表。

    过滤掉长度小于 ``min_length`` 的无效片段。

    Args:
        text: 清洗后的完整文本。
        min_length: 文本块最小有效长度。

    Returns:
        文本块字符串列表。
    """
    blocks = [block.strip() for block in text.split("\n\n") if block.strip()]
    return [b for b in blocks if len(b) >= min_length]


def normalize_whitespace(text: str) -> str:
    """规范化文本内部空白字符。

    将多个连续空格/制表符替换为单个空格。

    Args:
        text: 输入文本。

    Returns:
        规范化后的文本。
    """
    return re.sub(r"\s+", " ", text).strip()
