from __future__ import annotations

from dataclasses import dataclass
from typing import Any

ALLOWED_TABLES = {
    "dim_consumidores",
    "dim_produtos",
    "dim_vendedores",
    "fat_pedidos",
    "fat_pedido_total",
    "fat_itens_pedidos",
    "fat_avaliacoes_pedidos",
}


@dataclass(frozen=True)
class TableDoc:
    name: str
    purpose: str
    columns: dict[str, str]
    probable_joins: list[str]


BUSINESS_GLOSSARY = {
    "pedidos": "fat_pedidos e fat_pedido_total",
    "receita": "fat_pedido_total.valor_total_pago_brl",
    "vendas": "pedidos pagos/entregues agregados por período, produto ou categoria",
    "avaliações": "fat_avaliacoes_pedidos.avaliacao",
    "entrega no prazo": "fat_pedidos.entrega_no_prazo = 'sim'",
    "atraso": "fat_pedidos.diferenca_entrega_dias > 0",
}


TABLES: list[TableDoc] = [
    TableDoc(
        name="dim_consumidores",
        purpose="Dimensão de consumidores com localização.",
        columns={
            "id_consumidor": "ID único do consumidor.",
            "cidade": "Cidade do consumidor.",
            "estado": "UF do consumidor.",
        },
        probable_joins=["fat_pedidos.id_consumidor = dim_consumidores.id_consumidor"],
    ),
    TableDoc(
        name="dim_produtos",
        purpose="Dimensão de produtos e categoria.",
        columns={
            "id_produto": "ID único do produto.",
            "nome_produto": "Nome/título do produto.",
            "categoria_produto": "Categoria de produto.",
        },
        probable_joins=["fat_itens_pedidos.id_produto = dim_produtos.id_produto"],
    ),
    TableDoc(
        name="dim_vendedores",
        purpose="Dimensão de vendedores com localização.",
        columns={
            "id_vendedor": "ID único do vendedor.",
            "nome_vendedor": "Nome do vendedor.",
            "estado": "UF do vendedor.",
        },
        probable_joins=["fat_itens_pedidos.id_vendedor = dim_vendedores.id_vendedor"],
    ),
    TableDoc(
        name="fat_pedidos",
        purpose="Fato de pedidos com datas de entrega e SLA.",
        columns={
            "id_pedido": "ID único do pedido.",
            "status": "Status do pedido.",
            "pedido_compra_timestamp": "Data/hora da compra.",
            "tempo_entrega_dias": "Tempo real de entrega em dias.",
            "diferenca_entrega_dias": "Diferença entre entrega real e estimada.",
            "entrega_no_prazo": "Flag textual de entrega no prazo.",
        },
        probable_joins=[
            "fat_pedidos.id_pedido = fat_itens_pedidos.id_pedido",
            "fat_pedidos.id_pedido = fat_avaliacoes_pedidos.id_pedido",
        ],
    ),
    TableDoc(
        name="fat_pedido_total",
        purpose="Fato com valor total do pedido.",
        columns={
            "id_pedido": "ID único do pedido.",
            "id_consumidor": "ID do consumidor.",
            "status": "Status do pedido.",
            "valor_total_pago_brl": "Valor total pago em BRL.",
            "data_pedido": "Data de pedido em texto.",
        },
        probable_joins=[
            "fat_pedido_total.id_pedido = fat_pedidos.id_pedido",
            "fat_pedido_total.id_consumidor = dim_consumidores.id_consumidor",
        ],
    ),
    TableDoc(
        name="fat_itens_pedidos",
        purpose="Itens por pedido, produto e vendedor.",
        columns={
            "id_pedido": "ID do pedido.",
            "id_produto": "ID do produto.",
            "id_vendedor": "ID do vendedor.",
            "preco_BRL": "Preço do item em BRL.",
            "preco_frete": "Frete do item.",
        },
        probable_joins=[
            "fat_itens_pedidos.id_pedido = fat_pedidos.id_pedido",
            "fat_itens_pedidos.id_produto = dim_produtos.id_produto",
            "fat_itens_pedidos.id_vendedor = dim_vendedores.id_vendedor",
        ],
    ),
    TableDoc(
        name="fat_avaliacoes_pedidos",
        purpose="Avaliações de pedidos e comentários.",
        columns={
            "id_avaliacao": "ID da avaliação.",
            "id_pedido": "ID do pedido avaliado.",
            "avaliacao": "Nota de 1 a 5.",
            "comentario": "Texto da avaliação.",
        },
        probable_joins=["fat_avaliacoes_pedidos.id_pedido = fat_pedidos.id_pedido"],
    ),
]


def schema_prompt_block() -> str:
    lines: list[str] = ["Tabelas permitidas e semântica:"]
    for table in TABLES:
        lines.append(f"- {table.name}: {table.purpose}")
        for col, desc in table.columns.items():
            lines.append(f"  - {col}: {desc}")
        if table.probable_joins:
            lines.append("  - Joins prováveis:")
            for join in table.probable_joins:
                lines.append(f"    - {join}")
    lines.append("")
    lines.append("Glossário de negócio:")
    for k, v in BUSINESS_GLOSSARY.items():
        lines.append(f"- {k}: {v}")
    return "\n".join(lines)


def schema_snapshot_for_response() -> dict[str, Any]:
    return {
        "allowed_tables": sorted(ALLOWED_TABLES),
        "business_glossary": BUSINESS_GLOSSARY,
    }
