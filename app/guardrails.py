from __future__ import annotations

import re

from app.schema import ALLOWED_TABLES

FORBIDDEN_SQL_KEYWORDS = {
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "truncate",
    "replace",
    "attach",
    "detach",
    "pragma",
    "vacuum",
}


class SQLValidationError(ValueError):
    """Raised when generated SQL violates safety constraints."""


def _strip_sql_comments(sql: str) -> str:
    sql = re.sub(r"--.*?$", "", sql, flags=re.MULTILINE)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return sql


def _extract_tables(sql: str) -> set[str]:
    pattern = r"\b(?:from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)\b"
    return {match.lower() for match in re.findall(pattern, sql, flags=re.IGNORECASE)}


def validate_readonly_sql(sql: str) -> str:
    if not sql or not sql.strip():
        raise SQLValidationError("SQL vazia.")

    raw = sql.strip()
    if raw.count(";") > 1 or (raw.endswith(";") and raw[:-1].count(";") > 0):
        raise SQLValidationError("Múltiplas queries não são permitidas.")

    if ";" in raw[:-1]:
        raise SQLValidationError("Múltiplas queries não são permitidas.")

    normalized = _strip_sql_comments(raw).strip()
    lower = normalized.lower()

    if not (lower.startswith("select") or lower.startswith("with")):
        raise SQLValidationError("A consulta deve começar com SELECT ou CTE (WITH).")

    for keyword in FORBIDDEN_SQL_KEYWORDS:
        if re.search(rf"\b{re.escape(keyword)}\b", lower):
            raise SQLValidationError(f"Keyword proibida detectada: {keyword.upper()}")

    used_tables = _extract_tables(lower)
    invalid_tables = sorted(t for t in used_tables if t not in ALLOWED_TABLES)
    if invalid_tables:
        raise SQLValidationError(
            f"Tabelas fora do escopo detectadas: {', '.join(invalid_tables)}"
        )

    return raw[:-1] if raw.endswith(";") else raw
