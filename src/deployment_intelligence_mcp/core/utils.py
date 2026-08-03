from __future__ import annotations

import re
from typing import Any


def normalize_identifier(value: str) -> str:
    normalized = re.sub(r"[^0-9a-zA-Z_-]+", "-", value.strip().lower())
    normalized = re.sub(r"-+", "-", normalized)
    return normalized.strip("-")


def metadata_or_empty(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    return {"value": value}
