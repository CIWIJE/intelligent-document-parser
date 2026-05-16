"""结构化日志工具。

提供统一的日志记录器，基于 structlog 实现结构化输出。
"""

import structlog
import logging
import sys


def configure_logging() -> None:
    """配置全局日志格式。"""
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.dev.ConsoleRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    root_logger = logging.getLogger()
    root_logger.handlers = [handler]
    root_logger.setLevel(logging.INFO)


def get_logger(name: str):
    """获取指定名称的结构化日志记录器。

    Args:
        name: 日志记录器名称，通常传入 ``__name__``。

    Returns:
        structlog 绑定的日志记录器实例。
    """
    return structlog.get_logger(name)
