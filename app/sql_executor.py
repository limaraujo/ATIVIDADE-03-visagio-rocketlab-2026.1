from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SQLResult:
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    truncated: bool


class SQLiteExecutor:
    def __init__(self, db_path: str, timeout_seconds: int = 15) -> None:
        self.db_path = db_path
        self.timeout_seconds = timeout_seconds

    def run_select(self, sql: str, max_rows: int = 200) -> SQLResult:
        try:
            with sqlite3.connect(self.db_path, timeout=self.timeout_seconds) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(sql)
                rows = cursor.fetchmany(max_rows + 1)
                columns = [description[0] for description in cursor.description or []]
        except sqlite3.OperationalError as exc:
            raise RuntimeError(f"Erro SQL operacional: {exc}") from exc
        except sqlite3.DatabaseError as exc:
            raise RuntimeError(f"Erro no banco SQLite: {exc}") from exc

        truncated = len(rows) > max_rows
        visible_rows = rows[:max_rows]
        as_dict = [dict(row) for row in visible_rows]
        return SQLResult(
            columns=columns,
            rows=as_dict,
            row_count=len(as_dict),
            truncated=truncated,
        )
