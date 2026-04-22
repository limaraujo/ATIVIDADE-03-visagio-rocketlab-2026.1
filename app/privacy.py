from __future__ import annotations

import hashlib
from typing import Any

SENSITIVE_KEYS = ("id_consumidor", "id_vendedor", "nome_consumidor", "nome_vendedor")


def _mask_value(value: Any, salt: str = "atividade03") -> str:
    digest = hashlib.sha256(f"{salt}:{value}".encode("utf-8")).hexdigest()
    return f"anon_{digest[:10]}"


def anonymize_rows(rows: list[dict[str, Any]], enabled: bool = True) -> list[dict[str, Any]]:
    if not enabled:
        return rows
    anonymized: list[dict[str, Any]] = []
    for row in rows:
        mapped: dict[str, Any] = {}
        for key, value in row.items():
            if any(token in key.lower() for token in SENSITIVE_KEYS) and value is not None:
                mapped[key] = _mask_value(value)
            else:
                mapped[key] = value
        anonymized.append(mapped)
    return anonymized
