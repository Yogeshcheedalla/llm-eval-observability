# LLM Evaluation & Observability Platform

> **Automated prompt regression CI gate (`PASS`/`FAIL`), RAGAS-style faithfulness & answer relevance scoring, and OpenTelemetry-compatible span & cost telemetry in SQLite.**

---

## Problem Statement
Prompt edits and model swaps frequently degrade answer faithfulness in production without anyone noticing until users complain—and teams lack unified visibility into per-span latency and token cost.

---

## System Architecture
- **Eval & Telemetry Engine (`app/engine.py`)**: RAGAS-style `evaluate_suite` (faithfulness + relevance + CI threshold gate) and `record_span` / `telemetry_summary` for p95 latency and USD cost tracking.
- **API & Storage (`app/main.py`)**: FastAPI `/api/eval/run`, `/api/traces/span`, `/api/telemetry/summary` backed by SQLite `eval_obs.db`.
- **Frontend (`frontend/index.html`)**: 1-click regression gate & OTel span dashboard.

---

## Core Engineering Features
1. **Prompt Regression Suite Runner**: Evaluates batches of `(question, context, answer)` cases per `prompt_version`.
2. **Faithfulness & Answer Relevance Metrics**: Quantifies context grounding and query alignment.
3. **OpenTelemetry-Style Span Collector**: Captures `trace_id`, `span_name`, `duration_ms`, and `tokens`.
4. **p95 Latency & Cost Aggregator**: Computes live p95 span duration, total tokens, and USD cost.
5. **SQLite Persistence & `pytest` CI Verification**.

---

## Standout Features (Why This Outperforms Ad-Hoc Eval Scripts)
1. **Automated CI Regression Gate (`ci_gate: PASS | FAIL`)**
   - Compares average faithfulness against `min_faithfulness` so CI pipelines can block degraded prompts automatically.
2. **Per-Span Token & USD Cost Accounting**
   - Tracks cost and duration per pipeline stage (`retrieve`, `rerank`, `generate`) rather than only end-to-end totals.
3. **Zero-Config SQLite Observability Ledger**
   - Self-contained evaluation and trace store with zero external collector dependencies.

---

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/eval/run` | Evaluate a prompt version and return `PASS`/`FAIL` CI gate |
| `POST` | `/api/traces/span` | Record an execution span with duration and token count |
| `GET` | `/api/telemetry/summary` | Return total spans, p95 latency (ms), tokens, and USD cost |

---

## Quickstart & Testing
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# Open http://127.0.0.1:8000

pytest -q
```

---

## Interview Talking Points
- *"I built a CI regression gate that scores faithfulness and relevance per prompt version and fails builds below threshold, alongside span-level p95 latency and token cost telemetry."*
