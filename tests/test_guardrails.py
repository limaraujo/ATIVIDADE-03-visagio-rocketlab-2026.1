import pytest

from app.guardrails import SQLValidationError, validate_readonly_sql


def test_allows_simple_select() -> None:
    sql = "SELECT estado, COUNT(*) AS total FROM dim_consumidores GROUP BY estado"
    assert validate_readonly_sql(sql) == sql


def test_blocks_forbidden_keyword() -> None:
    with pytest.raises(SQLValidationError):
        validate_readonly_sql("DELETE FROM fat_pedidos")


def test_blocks_multiple_statements() -> None:
    with pytest.raises(SQLValidationError):
        validate_readonly_sql("SELECT * FROM dim_produtos; SELECT * FROM dim_vendedores")


def test_blocks_unknown_table() -> None:
    with pytest.raises(SQLValidationError):
        validate_readonly_sql("SELECT * FROM sqlite_master")
