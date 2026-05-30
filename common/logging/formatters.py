"""common/logging/formatters.py — JSON 结构化日志格式化器。

提供将日志记录转换为 JSON 格式的格式化器，便于日志采集和分析系统处理。
"""

import json
import logging
from datetime import datetime, timezone


class JSONFormatter(logging.Formatter):
    """JSON 结构化日志格式化器。

    将日志记录格式化为包含时间戳、级别、日志器名称、消息、模块、函数和行号的 JSON 字符串。
    若记录包含异常信息，也会一并加入输出。
    """

    def format(self, record: logging.LogRecord) -> str:
        """将日志记录格式化为 JSON 字符串。

        Args:
            record: Python logging 日志记录对象。

        Returns:
            JSON 格式的日志字符串。
        """
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry, ensure_ascii=False, default=str)
