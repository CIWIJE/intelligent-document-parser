"""DocumentLoader 单元测试。"""

import tempfile
from pathlib import Path

import pytest

from core.loader import DocxLoader, LoaderRegistry, PdfLoader


class TestPdfLoader:
    def test_load_nonexistent_file(self):
        loader = PdfLoader()
        with pytest.raises(FileNotFoundError):
            loader.load("/nonexistent/file.pdf")


class TestDocxLoader:
    def test_load_nonexistent_file(self):
        loader = DocxLoader()
        with pytest.raises(FileNotFoundError):
            loader.load("/nonexistent/file.docx")


class TestLoaderRegistry:
    def test_get_loader_pdf(self):
        reg = LoaderRegistry()
        loader = reg.get_loader("application/pdf")
        assert loader is not None
        assert isinstance(loader, PdfLoader)

    def test_get_loader_docx(self):
        reg = LoaderRegistry()
        loader = reg.get_loader(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        assert loader is not None
        assert isinstance(loader, DocxLoader)

    def test_get_loader_unsupported(self):
        reg = LoaderRegistry()
        assert reg.get_loader("application/zip") is None

    def test_load_file_not_found(self):
        reg = LoaderRegistry()
        with pytest.raises(FileNotFoundError):
            reg.load("/nonexistent/document.pdf")

    def test_load_unsupported_type(self, tmp_path: Path):
        bad_file = tmp_path / "test.zip"
        bad_file.write_text("fake")
        reg = LoaderRegistry()
        with pytest.raises(ValueError):
            reg.load(bad_file)
