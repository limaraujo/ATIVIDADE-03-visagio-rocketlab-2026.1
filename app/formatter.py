from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any

from app.sql_executor import SQLResult


@dataclass(frozen=True)
class AgentAnswer:
    question: str
    interpretation: str
    sql: str
    assumptions: list[str]
    result: SQLResult
    explanation: str
    selected_tables: list[str]
    candidate_sqls: list[str]
    attempts: int

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["result"] = {
            "columns": self.result.columns,
            "rows": self.result.rows,
            "row_count": self.result.row_count,
            "truncated": self.result.truncated,
        }
        return payload

    def to_pretty_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2, default=str)
