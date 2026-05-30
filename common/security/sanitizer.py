"""common/security/sanitizer.py — 输入净化和注入防御工具。

提供用户输入净化、提示注入检测、敏感数据脱敏、Cypher 参数校验和 SQL 标识符校验功能。
"""
import re
from typing import Final

MAX_INPUT_LENGTH: Final[int] = 4000

DANGEROUS_PATTERNS: Final[list[str]] = [
    r"ignore\s+(all\s+)?(previous|above)\s+(instructions|prompts|directions)",
    r"forget\s+(all\s+)?(previous|above)\s+(instructions|prompts)",
    r"you\s+are\s+now\s+DAN",
    r"<\|\s*im_start\s*\|>",
    r"<\|\s*im_end\s*\|>",
    r"system:\s*$",
]

SENSITIVE_PATTERNS: Final[list[str]] = [
    r"\b\d{17}[\dXx]\b",
    r"\b1[3-9]\d{9}\b",
    r"\b\d{6,10}\b",
]


def sanitize_user_input(text: str, max_length: int = MAX_INPUT_LENGTH) -> str:
    """净化用户输入，截断过长输入并去除首尾空白。

    Args:
        text: 用户输入的原始文本。
        max_length: 允许的最大字符长度，默认 4000。

    Returns:
        净化后的文本字符串。
    """
    if len(text) > max_length:
        text = text[:max_length]
    return text.strip()


def detect_prompt_injection(text: str) -> bool:
    """检测文本中是否包含提示注入攻击模式。

    Args:
        text: 待检测的文本。

    Returns:
        若检测到任何危险模式返回 True，否则返回 False。
    """
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in DANGEROUS_PATTERNS)


def mask_sensitive_data(text: str) -> str:
    """对文本中的敏感数据（身份证号、手机号等）进行脱敏替换。

    Args:
        text: 包含可能的敏感数据的文本。

    Returns:
        敏感信息替换为 "***REDACTED***" 后的文本。
    """
    for pattern in SENSITIVE_PATTERNS:
        text = re.sub(pattern, "***REDACTED***", text)
    return text


def sanitize_cypher_param(value: str) -> str:
    """校验 Cypher 查询参数值，防止 Cypher 注入攻击。

    Args:
        value: 待校验的参数值。

    Returns:
        校验通过的参数值。

    Raises:
        ValueError: 参数值中包含危险的 Cypher 关键字（如 MATCH, MERGE, DELETE 等）。
    """
    dangerous = ["MATCH", "MERGE", "CREATE", "DELETE", "DETACH", "REMOVE", "SET", "CALL", "UNWIND", "WITH"]
    for keyword in dangerous:
        if keyword.upper() in value.upper():
            raise ValueError(f"Dangerous keyword '{keyword}' detected in parameter value")
    return value


def sanitize_sql_identifier(name: str) -> str:
    """校验 SQL 标识符名称，防止 SQL 注入。

    Args:
        name: 待校验的 SQL 标识符名称（如表名、列名）。

    Returns:
        校验通过的标识符。

    Raises:
        ValueError: 标识符不符合规范的字符组成（仅允许字母、数字、下划线）。
    """
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", name):
        raise ValueError(f"Invalid SQL identifier: {name}")
    return name
