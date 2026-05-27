"""common/security/sanitizer.py — input sanitization and injection defense"""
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
    if len(text) > max_length:
        text = text[:max_length]
    return text.strip()


def detect_prompt_injection(text: str) -> bool:
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in DANGEROUS_PATTERNS)


def mask_sensitive_data(text: str) -> str:
    for pattern in SENSITIVE_PATTERNS:
        text = re.sub(pattern, "***REDACTED***", text)
    return text


def sanitize_cypher_param(value: str) -> str:
    dangerous = ["MATCH", "MERGE", "CREATE", "DELETE", "DETACH", "REMOVE", "SET", "CALL", "UNWIND", "WITH"]
    for keyword in dangerous:
        if keyword.upper() in value.upper():
            raise ValueError(f"Dangerous keyword '{keyword}' detected in parameter value")
    return value


def sanitize_sql_identifier(name: str) -> str:
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", name):
        raise ValueError(f"Invalid SQL identifier: {name}")
    return name
