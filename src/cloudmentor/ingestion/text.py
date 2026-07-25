from __future__ import annotations

import re

WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(value: str) -> str:
    text = value.replace("\x00", " ")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def compact_text(value: str) -> str:
    return WHITESPACE_RE.sub(" ", normalize_text(value)).strip()
