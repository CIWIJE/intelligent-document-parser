"""CLI 入口与命令编排引擎。

基于 Typer 构建命令行界面，提供单文件解析与批量目录处理两种模式。
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from config.settings import AppConfig
from core.extractor import Extractor
from core.exporter import ExportRegistry
from core.loader import LoaderRegistry
from utils.logger import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

app = typer.Typer(help="Intelligent Document Parser — 智能文档解析与结构化提取引擎")


def _load_config(config_path: Optional[str]) -> AppConfig:
    """加载应用配置。"""
    if config_path is None:
        default = Path(__file__).with_name("config.yaml")
        if default.exists():
            config_path = str(default)
        else:
            raise typer.BadParameter("config.yaml not found, please specify --config")
    return AppConfig.from_yaml(config_path)


@app.command()
def parse(
    file: str = typer.Argument(..., help="待解析的文件路径（PDF/DOCX/PNG）"),
    doc_type: str = typer.Option("contract", "--type", "-t", help="文档类型，对应 config.yaml 中的 schema 键"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="输出文件路径，默认 stdout"),
    fmt: str = typer.Option("stdout", "--format", "-f", help="输出格式: json|csv|stdout"),
    config: Optional[str] = typer.Option(None, "--config", "-c", help="自定义配置文件路径"),
) -> None:
    """解析单份文档并输出结构化结果。"""
    app_config = _load_config(config)
    schema = app_config.get_schema(doc_type)
    if schema is None:
        raise typer.BadParameter(f"Schema '{doc_type}' not found in config")

    loader = LoaderRegistry()
    extractor = Extractor(schema)
    exporter = ExportRegistry().get(fmt)

    try:
        text = loader.load(file)
    except (FileNotFoundError, ValueError) as exc:
        logger.error("load_failed", error=str(exc))
        raise typer.Exit(code=1) from exc

    result = extractor.extract(text)
    exporter.export([result], destination=output)

    logger.info(
        "parse_complete",
        file=file,
        matched=result.matched_fields,
        total=result.total_fields,
    )


@app.command()
def batch(
    directory: str = typer.Argument(..., help="待解析的目录路径"),
    doc_type: str = typer.Option("contract", "--type", "-t", help="文档类型"),
    output: str = typer.Option(..., "--output", "-o", help="输出文件路径"),
    fmt: str = typer.Option("json", "--format", "-f", help="输出格式: json|csv"),
    config: Optional[str] = typer.Option(None, "--config", "-c", help="自定义配置文件路径"),
) -> None:
    """批量解析目录下的所有支持格式文档。"""
    app_config = _load_config(config)
    schema = app_config.get_schema(doc_type)
    if schema is None:
        raise typer.BadParameter(f"Schema '{doc_type}' not found in config")

    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise typer.BadParameter(f"Directory not found: {directory}")

    loader = LoaderRegistry()
    extractor = Extractor(schema)
    exporter = ExportRegistry().get(fmt)

    results = []
    supported_exts = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}
    files = [f for f in dir_path.iterdir() if f.suffix.lower() in supported_exts]

    if not files:
        logger.warning("no_files_found", directory=str(dir_path))
        raise typer.Exit(code=0)

    for file in files:
        try:
            text = loader.load(file)
            result = extractor.extract(text)
            results.append(result)
            logger.info("processed", file=file.name, matched=result.matched_fields)
        except Exception as exc:
            logger.error("process_failed", file=file.name, error=str(exc))

    exporter.export(results, destination=output)
    logger.info("batch_complete", total=len(files), succeeded=len(results), output=output)


if __name__ == "__main__":
    app()
