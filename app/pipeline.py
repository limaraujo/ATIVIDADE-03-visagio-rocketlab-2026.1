from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from app.formatter import AgentAnswer
from app.guardrails import SQLValidationError, validate_readonly_sql
from app.schema_linking import SchemaLinker
from app.sql_executor import SQLiteExecutor
from app.value_retriever import ValueRetriever

if TYPE_CHECKING:
    from app.gemini_client import GeminiTextToSQLClient


class TextToSQLPipeline:
    def __init__(
        self,
        llm_client: "GeminiTextToSQLClient",
        executor: SQLiteExecutor,
        max_rows: int = 200,
        candidate_temperatures: tuple[float, ...] = (0.0, 0.2, 0.4),
        max_correction_retries: int = 1,
    ) -> None:
        self.llm_client = llm_client
        self.executor = executor
        self.max_rows = max_rows
        self.schema_linker = SchemaLinker()
        self.value_retriever = ValueRetriever(executor=executor)
        self.candidate_temperatures = candidate_temperatures
        self.max_correction_retries = max_correction_retries

    def ask(self, question: str) -> AgentAnswer:
        if not question.strip():
            raise ValueError("Pergunta vazia. Informe uma pergunta em linguagem natural.")

        link = self.schema_linker.link(question)
        schema_context = link.as_prompt_block()
        values_context = self.value_retriever.retrieve_context_block(link.selected_tables)

        generations = []
        for temp in self.candidate_temperatures:
            generation = self.llm_client.generate_sql(
                question=question,
                schema_context_block=schema_context,
                values_context_block=values_context,
                temperature=temp,
            )
            generations.append(generation)

        # Majority vote simples por SQL normalizada.
        normalized_counter = Counter(self._normalize_sql(item.sql) for item in generations)
        ranked_candidates = sorted(
            generations,
            key=lambda item: (
                normalized_counter[self._normalize_sql(item.sql)],
                -len(item.assumptions),
            ),
            reverse=True,
        )

        last_error: str | None = None
        attempts = 0
        chosen_generation = ranked_candidates[0]
        safe_sql = ""
        result = None

        for candidate in ranked_candidates:
            attempts += 1
            chosen_generation = candidate
            try:
                safe_sql = validate_readonly_sql(candidate.sql)
                result = self.executor.run_select(safe_sql, max_rows=self.max_rows)
                break
            except SQLValidationError as exc:
                last_error = f"SQL rejeitada pelos guardrails: {exc}"
            except RuntimeError as exc:
                last_error = str(exc)

            corrected = self._attempt_correction(
                question=question,
                failed_sql=candidate.sql,
                schema_context=schema_context,
                values_context=values_context,
                last_error=last_error or "erro desconhecido",
            )
            if corrected is not None:
                attempts += 1
                chosen_generation = corrected
                try:
                    safe_sql = validate_readonly_sql(corrected.sql)
                    result = self.executor.run_select(safe_sql, max_rows=self.max_rows)
                    break
                except (SQLValidationError, RuntimeError) as exc:
                    last_error = str(exc)

        if result is None:
            raise RuntimeError(last_error or "Não foi possível gerar uma SQL válida.")

        explanation = self._build_explanation(result.row_count, result.truncated)
        return AgentAnswer(
            question=question,
            interpretation=chosen_generation.interpretation,
            sql=safe_sql,
            assumptions=chosen_generation.assumptions,
            result=result,
            explanation=explanation,
            selected_tables=link.selected_tables,
            candidate_sqls=[item.sql for item in generations],
            attempts=attempts,
        )

    def _attempt_correction(
        self,
        question: str,
        failed_sql: str,
        schema_context: str,
        values_context: str,
        last_error: str,
    ):
        if self.max_correction_retries <= 0:
            return None
        for _ in range(self.max_correction_retries):
            corrected = self.llm_client.correct_sql(
                question=question,
                failed_sql=failed_sql,
                error_message=last_error,
                schema_context_block=schema_context,
                values_context_block=values_context,
            )
            return corrected
        return None

    @staticmethod
    def _normalize_sql(sql: str) -> str:
        return " ".join(sql.lower().replace("\n", " ").split())

    @staticmethod
    def _build_explanation(row_count: int, truncated: bool) -> str:
        if row_count == 0:
            return "A consulta foi executada, mas não retornou linhas para os filtros aplicados."
        if truncated:
            return (
                "A consulta retornou dados com sucesso, mas o resultado foi truncado para o limite configurado."
            )
        return "A consulta foi executada com sucesso e os resultados refletem a pergunta solicitada."
