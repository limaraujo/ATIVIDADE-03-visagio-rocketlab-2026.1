from __future__ import annotations

from typing import Any


def sort_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not rows:
        return rows
    numeric_keys = [
        key
        for key in rows[0].keys()
        if isinstance(rows[0].get(key), (int, float)) and key.lower() not in {"id_item"}
    ]
    if not numeric_keys:
        return rows
    primary = numeric_keys[-1]
    return sorted(rows, key=lambda item: item.get(primary) or 0, reverse=True)


def paginate_rows(rows: list[dict[str, Any]], limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
    safe_offset = max(0, offset)
    safe_limit = max(1, limit)
    return rows[safe_offset : safe_offset + safe_limit]
