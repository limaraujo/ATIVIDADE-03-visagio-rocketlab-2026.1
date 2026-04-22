from __future__ import annotations

from dataclasses import dataclass

from app.schema import TABLES


@dataclass(frozen=True)
class SchemaLinkResult:
    selected_tables: list[str]
    selected_columns: list[str]
    rationale: str

    def as_prompt_block(self) -> str:
        lines = [
            "Contexto de schema selecionado para a pergunta:",
            f"- Tabelas relevantes: {', '.join(self.selected_tables) or '(nenhuma)'}",
            "- Colunas relevantes:",
        ]
        if self.selected_columns:
            lines.extend([f"  - {col}" for col in self.selected_columns])
        else:
            lines.append("  - (nenhuma)")
        lines.append(f"- Racional: {self.rationale}")
        return "\n".join(lines)


class SchemaLinker:
    """
    Heurística leve de schema linking.
    Inspirada no conceito de schema selector de abordagens como CHESS/MAC-SQL.
    """

    def link(self, question: str) -> SchemaLinkResult:
        q = question.lower()
        score_table: dict[str, int] = {}
        matched_columns: list[str] = []

        keyword_map = {
            "receita": ["fat_pedido_total", "fat_itens_pedidos"],
            "faturamento": ["fat_pedido_total", "fat_itens_pedidos"],
            "pedido": ["fat_pedidos", "fat_pedido_total", "fat_itens_pedidos"],
            "entrega": ["fat_pedidos"],
            "atraso": ["fat_pedidos"],
            "avali": ["fat_avaliacoes_pedidos"],
            "nota": ["fat_avaliacoes_pedidos"],
            "vendedor": ["dim_vendedores", "fat_itens_pedidos"],
            "produto": ["dim_produtos", "fat_itens_pedidos"],
            "categoria": ["dim_produtos", "fat_itens_pedidos"],
            "consumidor": ["dim_consumidores", "fat_pedidos", "fat_pedido_total"],
            "estado": ["dim_consumidores", "dim_vendedores"],
            "cidade": ["dim_consumidores", "dim_vendedores"],
            "mês": ["fat_pedido_total", "fat_pedidos"],
            "mes": ["fat_pedido_total", "fat_pedidos"],
        }

        for key, tables in keyword_map.items():
            if key in q:
                for table in tables:
                    score_table[table] = score_table.get(table, 0) + 2

        for table in TABLES:
            for col in table.columns:
                normalized = col.lower()
                if normalized in q or normalized.replace("_", " ") in q:
                    score_table[table.name] = score_table.get(table.name, 0) + 3
                    matched_columns.append(f"{table.name}.{col}")

        if not score_table:
            selected_tables = [t.name for t in TABLES[:4]]
            rationale = "Sem match forte; usando tabelas de cobertura geral para e-commerce."
        else:
            selected_tables = [
                name for name, _ in sorted(score_table.items(), key=lambda item: item[1], reverse=True)[:4]
            ]
            rationale = "Seleção baseada em termos de negócio e colunas mencionadas na pergunta."

        return SchemaLinkResult(
            selected_tables=selected_tables,
            selected_columns=sorted(set(matched_columns))[:20],
            rationale=rationale,
        )
