from app.sql_executor import SQLiteExecutor


def test_executor_returns_rows() -> None:
    executor = SQLiteExecutor(db_path="banco.db")
    result = executor.run_select("SELECT status FROM fat_pedidos LIMIT 3", max_rows=3)
    assert result.row_count <= 3
    assert "status" in result.columns
