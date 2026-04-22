from __future__ import annotations

from dataclasses import dataclass

from app.sql_executor import SQLiteExecutor


@dataclass(frozen=True)
class RetrievedValue:
    table: str
    column: str
    values: list[str]


class ValueRetriever:
    """
    Recupera valores distintos de colunas categóricas para ajudar o modelo
    a acertar filtros e agrupamentos.
    """

    CANDIDATE_COLUMNS = (
        ("fat_pedidos", "status"),
        ("fat_pedido_total", "status"),
        ("fat_pedidos", "entrega_no_prazo"),
        ("dim_consumidores", "estado"),
        ("dim_consumidores", "cidade"),
        ("dim_vendedores", "estado"),
        ("dim_vendedores", "cidade"),
        ("dim_produtos", "categoria_produto"),
    )

    def __init__(self, executor: SQLiteExecutor, distinct_limit: int = 20) -> None:
        self.executor = executor
        self.distinct_limit = distinct_limit

    def get_distinct_values(self, table: str, column: str) -> list[str]:
        sql = (
            f"SELECT DISTINCT {column} AS value "
            f"FROM {table} "
            f"WHERE {column} IS NOT NULL "
            f"LIMIT {self.distinct_limit}"
        )
        result = self.executor.run_select(sql, max_rows=self.distinct_limit)
        values = []
        for row in result.rows:
            value = row.get("value")
            if value is not None:
                values.append(str(value))
        return values

    def retrieve_context_block(self, selected_tables: list[str]) -> str:
        lines = ["Valores de referência recuperados do banco:"]
        hits = 0
        for table, column in self.CANDIDATE_COLUMNS:
            if table not in selected_tables:
                continue
            values = self.get_distinct_values(table, column)
            if not values:
                continue
            lines.append(f"- {table}.{column}: {', '.join(values[:10])}")
            hits += 1

        if hits == 0:
            lines.append("- (nenhum valor de referência encontrado para as tabelas selecionadas)")
        return "\n".join(lines)
