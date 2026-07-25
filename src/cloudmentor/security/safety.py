from __future__ import annotations

import html
import re

SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)aws_secret_access_key\s*=\s*['\"]?[^'\"\s]+"),
    re.compile(r"(?i)aws_session_token\s*=\s*['\"]?[^'\"\s]+"),
    re.compile(r"(?i)(password|token|api[_-]?key)\s*[:=]\s*['\"]?[^'\"\s]+"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def escape_markdown_html(value: str) -> str:
    return html.escape(value, quote=True)


def contains_secret_like_value(value: str) -> bool:
    return any(pattern.search(value) for pattern in SECRET_PATTERNS)


def redact_secret_like_values(value: str) -> str:
    redacted = value
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    return redacted


def limit_text(value: str, max_chars: int, *, label: str = "input") -> str:
    if len(value) > max_chars:
        raise ValueError(f"{label} is too long. Limit it to {max_chars} characters.")
    return value
