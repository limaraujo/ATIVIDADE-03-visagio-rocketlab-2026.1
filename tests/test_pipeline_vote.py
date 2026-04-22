from dataclasses import dataclass

from app.pipeline import TextToSQLPipeline
from app.sql_executor import SQLResult


@dataclass(frozen=True)
class SQLGeneration:
    interpretation: str
    sql: str
    assumptions: list[str]


class FakeLLM:
    def __init__(self) -> None:
        self.calls = 0

    def generate_sql(self, question: str, schema_context_block: str, values_context_block: str, temperature: float):
        self.calls += 1
        if self.calls <= 2:
            return SQLGeneration(
                interpretation="teste",
                sql="SELECT status, COUNT(*) AS total FROM fat_pedidos GROUP BY status",
                assumptions=[],
            )
        return SQLGeneration(
            interpretation="teste",
            sql="SELECT * FROM fat_pedidos LIMIT 3",
            assumptions=[],
        )

    def correct_sql(self, **kwargs):
        return SQLGeneration(
            interpretation="corrigida",
            sql="SELECT status, COUNT(*) AS total FROM fat_pedidos GROUP BY status",
            assumptions=[],
        )


class FakeExecutor:
    def run_select(self, sql: str, max_rows: int = 200):
        if "group by status" in sql.lower():
            return SQLResult(
                columns=["status", "total"],
                rows=[{"status": "delivered", "total": 10}],
                row_count=1,
                truncated=False,
            )
        return SQLResult(columns=["id_pedido"], rows=[], row_count=0, truncated=False)


def test_majority_vote_prefers_most_frequent_sql() -> None:
    pipeline = TextToSQLPipeline(
        llm_client=FakeLLM(),  # type: ignore[arg-type]
        executor=FakeExecutor(),  # type: ignore[arg-type]
        candidate_temperatures=(0.0, 0.2, 0.4),
    )
    answer = pipeline.ask("Quantos pedidos por status?")
    assert "group by status" in answer.sql.lower()
    assert answer.result.row_count == 1
