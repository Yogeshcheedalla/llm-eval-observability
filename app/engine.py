import json
import re
import sqlite3
import time
from typing import Any, Dict, List


def init_db(db_path: str) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS eval_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                suite_name TEXT NOT NULL,
                prompt_version TEXT NOT NULL,
                faithfulness REAL NOT NULL,
                relevance REAL NOT NULL,
                passed INTEGER NOT NULL,
                created_at REAL NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS otel_spans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trace_id TEXT NOT NULL,
                span_name TEXT NOT NULL,
                duration_ms REAL NOT NULL,
                tokens INTEGER NOT NULL,
                cost_usd REAL NOT NULL,
                created_at REAL NOT NULL
            )"""
        )


def _tok(s: str) -> set:
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def evaluate_suite(db_path: str, suite_name: str, prompt_version: str, cases: List[Dict[str, str]], min_faithfulness: float = 0.6) -> Dict[str, Any]:
    faith_scores = []
    rel_scores = []
    for c in cases:
        ans_t = _tok(c.get("answer", ""))
        ctx_t = _tok(c.get("context", ""))
        q_t = _tok(c.get("question", ""))
        faith = len(ans_t & ctx_t) / max(1, len(ans_t))
        rel = len(ans_t & q_t) / max(1, len(q_t))
        faith_scores.append(faith)
        rel_scores.append(rel)

    avg_faith = round(sum(faith_scores) / max(1, len(faith_scores)), 3)
    avg_rel = round(sum(rel_scores) / max(1, len(rel_scores)), 3)
    passed = avg_faith >= min_faithfulness

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "INSERT INTO eval_runs (suite_name, prompt_version, faithfulness, relevance, passed, created_at) VALUES (?,?,?,?,?,?)",
            (suite_name, prompt_version, avg_faith, avg_rel, int(passed), time.time()),
        )
    return {
        "suite_name": suite_name,
        "prompt_version": prompt_version,
        "faithfulness": avg_faith,
        "relevance": avg_rel,
        "ci_gate": "PASS" if passed else "FAIL",
        "cases_evaluated": len(cases),
    }


def record_span(db_path: str, trace_id: str, span_name: str, duration_ms: float, tokens: int) -> Dict[str, Any]:
    cost_usd = round(tokens * 0.000002, 6)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "INSERT INTO otel_spans (trace_id, span_name, duration_ms, tokens, cost_usd, created_at) VALUES (?,?,?,?,?,?)",
            (trace_id, span_name, duration_ms, tokens, cost_usd, time.time()),
        )
    return {"trace_id": trace_id, "span_name": span_name, "duration_ms": duration_ms, "tokens": tokens, "cost_usd": cost_usd}


def telemetry_summary(db_path: str) -> Dict[str, Any]:
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute("SELECT duration_ms, tokens, cost_usd FROM otel_spans").fetchall()
    if not rows:
        return {"spans": 0, "p95_ms": 0.0, "total_tokens": 0, "total_cost_usd": 0.0}
    durs = sorted(r[0] for r in rows)
    p95 = durs[int(0.95 * (len(durs) - 1))]
    return {
        "spans": len(rows),
        "p95_ms": round(p95, 2),
        "total_tokens": sum(r[1] for r in rows),
        "total_cost_usd": round(sum(r[2] for r in rows), 6),
    }
