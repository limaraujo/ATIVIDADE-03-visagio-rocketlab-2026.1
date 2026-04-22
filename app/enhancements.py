from __future__ import annotations

from typing import Any

from app.charting import suggest_chart, suggest_chart_from_rows
from app.formatter import AgentAnswer
from app.postprocessing import paginate_rows, sort_rows
from app.privacy import anonymize_rows


def build_enhanced_payload(
    answer: AgentAnswer,
    anonymize: bool = False,
    page_limit: int = 50,
    page_offset: int = 0,
) -> dict[str, Any]:
    payload = answer.to_dict()
    rows = payload["result"]["rows"]
    rows = sort_rows(rows)
    rows = anonymize_rows(rows, enabled=anonymize)
    rows = paginate_rows(rows, limit=page_limit, offset=page_offset)
    payload["result"]["rows"] = rows
    payload["result"]["row_count"] = len(rows)
    cols = payload["result"]["columns"]
    chart_spec = None
    if cols and rows:
        chart_spec = suggest_chart_from_rows(cols, rows) or suggest_chart(cols)
    payload["chart"] = chart_spec.__dict__ if chart_spec else None
    return payload
