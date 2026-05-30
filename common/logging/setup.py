"""common/logging/setup.py — 结构化日志配置。

提供统一的日志配置入口，整合标准 logging 和 structlog，
输出 JSON 格式的结构化日志供日志采集系统消费。
"""

import logging
import structlog
from common.logging.formatters import JSONFormatter


def setup_logging(log_level: str = "INFO") -> None:
    """配置应用程序的结构化日志。

    设置 root logger 为 JSON 格式输出，并配置 structlog 的处理管道，
    包括日志级别过滤、日志器名称、时间戳、异常格式化等处理器。

    Args:
        log_level: 日志级别字符串，如 "DEBUG"、"INFO"、"WARNING"、"ERROR"。
    """
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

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
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str):
    """获取指定名称的 structlog 日志器。

    Args:
        name: 日志器名称，通常使用 __name__。

    Returns:
        配置好的 structlog BoundLogger 实例。
    """
    return structlog.get_logger(name)
