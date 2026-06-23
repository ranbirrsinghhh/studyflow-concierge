"""Small privacy and validation helpers for local-first agent tools."""

from __future__ import annotations

import html
import re


MAX_MESSAGE_LENGTH = 2000
MAX_TITLE_LENGTH = 120

SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|password|secret|token)\s*[:=]\s*['\"]?[\w\-\.]{8,}"),
    re.compile(r"sk-[A-Za-z0-9_\-]{16,}"),
]


def sanitize_text(value: str, max_length: int = MAX_MESSAGE_LENGTH) -> str:
    """Normalize text for storage and HTML display."""
    compact = " ".join((value or "").replace("\x00", "").split())
    return html.escape(compact[:max_length], quote=True)


def title_case_safe(value: str) -> str:
    cleaned = sanitize_text(value, MAX_TITLE_LENGTH)
    return cleaned[0].upper() + cleaned[1:] if cleaned else "Untitled task"


def contains_secret(value: str) -> bool:
    return any(pattern.search(value or "") for pattern in SECRET_PATTERNS)


def security_note() -> dict:
    return {
        "mode": "local-first",
        "storage": "Tasks are stored in ./data/tasks.json on this computer.",
        "keys": "No API keys are required or hardcoded.",
        "validation": "User messages are length-limited, sanitized, and checked for likely secrets.",
    }
