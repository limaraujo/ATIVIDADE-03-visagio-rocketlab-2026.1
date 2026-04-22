from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.cli import build_pipeline
from app.enhancements import build_enhanced_payload

app = FastAPI(title="Text-to-SQL E-commerce Agent", version="1.0.0")
pipeline = build_pipeline()


class QueryRequest(BaseModel):
    question: str = Field(min_length=1)
    anonymize: bool = False
    page_limit: int = 50
    page_offset: int = 0


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/query")
def query(data: QueryRequest):
    try:
        answer = pipeline.ask(data.question)
        return build_enhanced_payload(
            answer=answer,
            anonymize=data.anonymize,
            page_limit=data.page_limit,
            page_offset=data.page_offset,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
