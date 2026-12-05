# LLM Evaluation & Observability Platform

Prompt regression CI gate, RAGAS-style faithfulness/relevance scoring, and OpenTelemetry-compatible span & cost telemetry in SQLite.

## Core Features
1. Prompt regression test suite runner
2. Faithfulness & Answer Relevance metrics
3. OpenTelemetry-style span collector (`trace_id`, `span_name`, `duration_ms`, `tokens`)
4. Cost & p95 latency telemetry aggregator
5. SQLite persistence & dark-mode dashboard UI

## Standout Features (Interviewer Differentiators)
1. **Automated CI Regression Gate (`PASS`/`FAIL`)**: Blocks prompt regressions below configurable faithfulness thresholds.
2. **Distributed Span Cost Accounting**: Tracks per-span token usage and USD cost alongside p95 latency.
3. **Zero-Config Telemetry Store**: Self-contained SQLite trace & eval ledger ready for CI pipelines.

## Quickstart
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest -q
```
