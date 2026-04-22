from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ChartSpec:
    chart_type: str
    x: str
    y: str
    title: str


def _is_number(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return True
    return False


def suggest_chart_from_rows(columns: list[str], rows: list[dict[str, Any]]) -> ChartSpec | None:
    """Escolhe eixos x/y com base em tipos reais das linhas (categórico vs numérico)."""
    if len(columns) < 2 or not rows:
        return None
    sample = rows[0]
    numeric_cols: list[str] = []
    other_cols: list[str] = []
    for col in columns:
        vals = [row.get(col) for row in rows[:50]]
        if vals and all(_is_number(v) for v in vals if v is not None):
            numeric_cols.append(col)
        else:
            other_cols.append(col)
    if not numeric_cols:
        return None
    y = numeric_cols[0]
    if len(numeric_cols) > 1:
        for c in numeric_cols:
            low = c.lower()
            if any(t in low for t in ("total", "valor", "receita", "medio", "médio", "count", "qtd", "quantidade")):
                y = c
                break
    if other_cols:
        x = other_cols[0]
    elif len(numeric_cols) >= 2:
        x, y = numeric_cols[0], numeric_cols[1]
        return ChartSpec("scatter", x=x, y=y, title="Relação entre métricas")
    else:
        x = next((c for c in columns if c != y), columns[0])
    if x == y:
        return None
    lower_x = x.lower()
    if any(token in lower_x for token in ("data", "mes", "mês", "timestamp", "pedido")):
        return ChartSpec("line", x=x, y=y, title="Evolução temporal")
    return ChartSpec("bar", x=x, y=y, title="Comparativo")


def suggest_chart(columns: list[str]) -> ChartSpec | None:
    if len(columns) < 2:
        return None
    lower = [col.lower() for col in columns]
    x, y = columns[0], columns[1]
    if any(token in lower[0] for token in ("data", "mes", "mês", "timestamp")):
        return ChartSpec("line", x=x, y=y, title="Evolução temporal")
    if any(token in lower[1] for token in ("total", "valor", "receita", "count", "qtd", "quantidade", "medio", "médio")):
        return ChartSpec("bar", x=x, y=y, title="Comparativo por categoria")
    return ChartSpec("bar", x=x, y=y, title="Distribuição dos resultados")
