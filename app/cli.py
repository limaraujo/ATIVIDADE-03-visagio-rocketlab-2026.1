from __future__ import annotations

import argparse
import sys

from app.config import load_settings
from app.gemini_client import GeminiTextToSQLClient
from app.pipeline import TextToSQLPipeline
from app.sql_executor import SQLiteExecutor


def build_pipeline() -> TextToSQLPipeline:
    settings = load_settings()
    llm_client = GeminiTextToSQLClient(
        api_key=settings.gemini_api_key,
        model_name=settings.gemini_model,
        fallback_models=settings.gemini_fallback_models,
        max_retries=settings.gemini_max_retries,
        retry_base_seconds=settings.gemini_retry_base_seconds,
    )
    executor = SQLiteExecutor(
        db_path=settings.sqlite_path,
        timeout_seconds=settings.query_timeout_seconds,
    )
    return TextToSQLPipeline(
        llm_client=llm_client,
        executor=executor,
        max_rows=settings.max_rows,
        candidate_temperatures=settings.candidate_temperatures,
        max_correction_retries=settings.max_correction_retries,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Agente Text-to-SQL para banco SQLite de e-commerce."
    )
    parser.add_argument(
        "--question",
        "-q",
        required=True,
        help='Pergunta em linguagem natural. Ex: "Top 10 produtos mais vendidos".',
    )
    args = parser.parse_args()

    try:
        pipeline = build_pipeline()
        answer = pipeline.ask(args.question)
    except Exception as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    print(answer.to_pretty_json())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
