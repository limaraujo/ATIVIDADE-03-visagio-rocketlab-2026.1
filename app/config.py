from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    gemini_model: str = "gemini-2.5-flash"
    sqlite_path: str = "banco.db"
    max_rows: int = 200
    query_timeout_seconds: int = 15
    candidate_temperatures: tuple[float, ...] = (0.0, 0.2, 0.4)
    max_correction_retries: int = 1
    gemini_max_retries: int = 3
    gemini_retry_base_seconds: float = 1.0
    gemini_fallback_models: tuple[str, ...] = ("gemini-2.5-flash-lite",)


def load_settings() -> Settings:
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "Defina GOOGLE_API_KEY (ou GEMINI_API_KEY) no arquivo .env antes de executar."
        )

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    sqlite_path = os.getenv("SQLITE_DB_PATH", "banco.db")
    max_rows = int(os.getenv("MAX_ROWS", "200"))
    timeout = int(os.getenv("SQLITE_TIMEOUT_SECONDS", "15"))
    temperatures_raw = os.getenv("CANDIDATE_TEMPERATURES", "0.0,0.2,0.4")
    temperatures = tuple(
        float(part.strip()) for part in temperatures_raw.split(",") if part.strip()
    )
    retries = int(os.getenv("MAX_CORRECTION_RETRIES", "1"))
    gemini_max_retries = int(os.getenv("GEMINI_MAX_RETRIES", "3"))
    gemini_retry_base_seconds = float(os.getenv("GEMINI_RETRY_BASE_SECONDS", "1.0"))
    fallback_raw = os.getenv("GEMINI_FALLBACK_MODELS", "gemini-2.5-flash-lite")
    fallback_models = tuple(part.strip() for part in fallback_raw.split(",") if part.strip())

    return Settings(
        gemini_api_key=api_key,
        gemini_model=model,
        sqlite_path=sqlite_path,
        max_rows=max_rows,
        query_timeout_seconds=timeout,
        candidate_temperatures=temperatures or (0.0, 0.2, 0.4),
        max_correction_retries=retries,
        gemini_max_retries=gemini_max_retries,
        gemini_retry_base_seconds=gemini_retry_base_seconds,
        gemini_fallback_models=fallback_models,
    )
