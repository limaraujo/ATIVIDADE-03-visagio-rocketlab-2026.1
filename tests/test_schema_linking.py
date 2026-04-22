from app.schema_linking import SchemaLinker


def test_schema_linker_selects_sales_tables() -> None:
    linker = SchemaLinker()
    result = linker.link("Qual a receita total por categoria de produto?")
    assert "fat_pedido_total" in result.selected_tables or "fat_itens_pedidos" in result.selected_tables
