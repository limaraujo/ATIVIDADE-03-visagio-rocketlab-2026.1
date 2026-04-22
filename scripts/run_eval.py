from __future__ import annotations

import json
import time
from pathlib import Path

from app.cli import build_pipeline


def main() -> None:
    questions_path = Path("eval/evaluation_questions.json")
    questions = json.loads(questions_path.read_text(encoding="utf-8"))
    pipeline = build_pipeline()

    success = 0
    failures = 0
    durations: list[float] = []
    details = []

    for question in questions:
        start = time.perf_counter()
        try:
            answer = pipeline.ask(question)
            elapsed = time.perf_counter() - start
            durations.append(elapsed)
            success += 1
            details.append(
                {
                    "question": question,
                    "ok": True,
                    "latency_seconds": round(elapsed, 3),
                    "rows": answer.result.row_count,
                }
            )
        except Exception as exc:
            elapsed = time.perf_counter() - start
            durations.append(elapsed)
            failures += 1
            details.append(
                {
                    "question": question,
                    "ok": False,
                    "latency_seconds": round(elapsed, 3),
                    "error": str(exc),
                }
            )

    summary = {
        "total_questions": len(questions),
        "success_count": success,
        "failure_count": failures,
        "success_rate": round(success / len(questions), 3) if questions else 0.0,
        "avg_latency_seconds": round(sum(durations) / len(durations), 3) if durations else 0.0,
        "details": details,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
