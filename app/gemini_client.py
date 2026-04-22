from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass

from google import genai
from google.genai import types

from app.schema import schema_prompt_block


@dataclass(frozen=True)
class SQLGeneration:
    interpretation: str
    sql: str
    assumptions: list[str]


class GeminiTextToSQLClient:
    def __init__(
        self,
        api_key: str,
        model_name: str,
        fallback_models: tuple[str, ...] = ("gemini-2.5-flash-lite",),
        max_retries: int = 3,
        retry_base_seconds: float = 1.0,
    ) -> None:
        self.model_name = model_name
        self.fallback_models = tuple(m for m in fallback_models if m and m != model_name)
        self.max_retries = max_retries
        self.retry_base_seconds = retry_base_seconds
        self.client = genai.Client(api_key=api_key)

    @staticmethod
    def _is_retryable_error(exc: Exception) -> bool:
        text = str(exc).lower()
        retryable_markers = (
            "503",
            "unavailable",
            "resource_exhausted",
            "429",
            "deadline_exceeded",
            "temporarily unavailable",
            "high demand",
        )
        return any(marker in text for marker in retryable_markers)

    def _generate_with_resilience(self, contents: str, config: types.GenerateContentConfig):
        models_to_try = (self.model_name, *self.fallback_models)
        last_exc: Exception | None = None

        for model in models_to_try:
            for attempt in range(self.max_retries + 1):
                try:
                    return self.client.models.generate_content(
                        model=model,
                        contents=contents,
                        config=config,
                    )
                except Exception as exc:  # pragma: no cover - depende da API externa
                    last_exc = exc
                    if not self._is_retryable_error(exc):
                        raise RuntimeError(f"Falha na chamada ao Gemini: {exc}") from exc
                    if attempt >= self.max_retries:
                        break
                    delay = self.retry_base_seconds * (2**attempt)
                    jitter = random.uniform(0.0, 0.25)
                    time.sleep(delay + jitter)

        raise RuntimeError(
            "Falha na chamada ao Gemini após retries e fallback de modelo. "
            f"Último erro: {last_exc}"
        )

    def _parse_json_payload(self, text: str) -> SQLGeneration:
        try:
            payload = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Resposta JSON inválida do modelo: {text}") from exc

        interpretation = str(payload.get("interpretation", "")).strip()
        sql = str(payload.get("sql", "")).strip()
        assumptions_raw = payload.get("assumptions", [])
        assumptions = [str(item) for item in assumptions_raw] if isinstance(assumptions_raw, list) else []

        if not sql:
            raise RuntimeError("Modelo não retornou SQL.")

        return SQLGeneration(
            interpretation=interpretation or "Interpretação não fornecida pelo modelo.",
            sql=sql,
            assumptions=assumptions,
        )

    def generate_sql(
        self,
        question: str,
        schema_context_block: str = "",
        values_context_block: str = "",
        temperature: float = 0.1,
    ) -> SQLGeneration:
        system_instruction = (
            "Você é um especialista em Text-to-SQL para SQLite.\n"
            "Converta perguntas de negócio em SQL de leitura segura.\n"
            "Regras obrigatórias:\n"
            "1) Gere apenas SELECT (ou WITH ... SELECT).\n"
            "2) Nunca use INSERT/UPDATE/DELETE/DROP/ALTER/PRAGMA.\n"
            "3) Use somente tabelas e colunas existentes no schema.\n"
            "4) Quando houver agregações, use aliases claros.\n"
            "5) Responda EXCLUSIVAMENTE em JSON no formato:\n"
            '{"interpretation":"...", "sql":"...", "assumptions":["..."]}\n\n'
            f"{schema_prompt_block()}\n\n"
            f"{schema_context_block}\n\n"
            f"{values_context_block}"
        )

        contents = (
            "Pergunta do usuário:\n"
            f"{question}\n\n"
            "Retorne somente o JSON solicitado."
        )

        config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json",
            system_instruction=system_instruction,
        )

        response = self._generate_with_resilience(contents=contents, config=config)

        text = (response.text or "").strip()
        if not text:
            raise RuntimeError("Modelo retornou resposta vazia.")
        return self._parse_json_payload(text)

    def correct_sql(
        self,
        question: str,
        failed_sql: str,
        error_message: str,
        schema_context_block: str = "",
        values_context_block: str = "",
    ) -> SQLGeneration:
        system_instruction = (
            "Você é um especialista em depuração de SQL para SQLite.\n"
            "Corrija a query mantendo SEMPRE apenas leitura (SELECT ou WITH ... SELECT).\n"
            "Retorne EXCLUSIVAMENTE JSON:\n"
            '{"interpretation":"...", "sql":"...", "assumptions":["..."]}\n\n'
            f"{schema_prompt_block()}\n\n"
            f"{schema_context_block}\n\n"
            f"{values_context_block}"
        )

        contents = (
            "Pergunta original:\n"
            f"{question}\n\n"
            "SQL que falhou:\n"
            f"{failed_sql}\n\n"
            "Erro observado:\n"
            f"{error_message}\n\n"
            "Corrija e retorne somente JSON."
        )
        config = types.GenerateContentConfig(
            temperature=0.0,
            response_mime_type="application/json",
            system_instruction=system_instruction,
        )
        response = self._generate_with_resilience(contents=contents, config=config)
        text = (response.text or "").strip()
        if not text:
            raise RuntimeError("Modelo retornou resposta vazia na autocorreção.")
        return self._parse_json_payload(text)
