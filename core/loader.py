"""文档加载器。

按 MIME 类型分派对应的加载策略，将 PDF/DOCX/PNG 转换为纯文本，避免一次性读入大文件导致 OOM。
"""

from __future__ import annotations

import mimetypes
import os
from pathlib import Path
from typing import Optional, Protocol

from utils.logger import get_logger

logger = get_logger(__name__)


class DocumentLoader(Protocol):
    """文档加载器协议。"""

    def load(self, path: str | Path) -> str:
        """将文档加载为纯文本。

        Args:
            path: 文件系统路径。

        Returns:
            文档的纯文本内容。
        """
        ...


class PdfLoader:
    """PDF 文档加载器，基于 pdfplumber。"""

    def load(self, path: str | Path) -> str:
        """加载 PDF 并提取全部页面文本。"""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        import pdfplumber

        text_parts: list[str] = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return "\n\n".join(text_parts)


class DocxLoader:
    """Word 文档加载器，基于 python-docx。"""

    def load(self, path: str | Path) -> str:
        """加载 DOCX 并提取全部段落文本。"""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        from docx import Document

        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs)


class ImageLoader:
    """图片 OCR 加载器，基于 Pillow + pytesseract（简易占位实现）。

    注：生产环境建议接入更高精度的 OCR 服务或模型。
    """

    def load(self, path: str | Path) -> str:
        """加载图片并尝试 OCR 提取文本。

        当 pytesseract 未安装时，返回提示文本而非抛出异常，保证骨架可运行。
        """
        try:
            import pytesseract
            from PIL import Image

            image = Image.open(path)
            return pytesseract.image_to_string(image, lang="chi_sim+eng")
        except ImportError:
            logger.warning("pytesseract not installed, returning placeholder text")
            return f"[IMAGE_PLACEHOLDER: {Path(path).name}]"


class LoaderRegistry:
    """加载器注册表，按 MIME 类型分派具体加载器。"""

    def __init__(self) -> None:
        self._loaders: dict[str, DocumentLoader] = {
            "application/pdf": PdfLoader(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": DocxLoader(),
            "image/png": ImageLoader(),
            "image/jpeg": ImageLoader(),
        }

    def get_loader(self, mime_type: str) -> Optional[DocumentLoader]:
        """按 MIME 类型获取对应加载器。

        Args:
            mime_type: 文件的 MIME 类型字符串。

        Returns:
            匹配的加载器实例，未找到时返回 ``None``。
        """
        return self._loaders.get(mime_type)

    def load(self, path: str | Path) -> str:
        """自动检测文件类型并加载为文本。

        Args:
            path: 文件路径。

        Returns:
            提取的纯文本内容。

        Raises:
            ValueError: 文件类型不支持时抛出。
            FileNotFoundError: 文件不存在时抛出。
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        mime, _ = mimetypes.guess_type(str(path))
        if mime is None:
            # 按扩展名兜底
            ext = path.suffix.lower()
            fallback_map = {
                ".pdf": "application/pdf",
                ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
            }
            mime = fallback_map.get(ext)

        loader = self.get_loader(mime) if mime else None
        if loader is None:
            raise ValueError(f"Unsupported file type: {mime or path.suffix}")

        logger.info("loading_document", path=str(path), mime=mime)
        return loader.load(path)
