import os
import tempfile
from fastapi.testclient import TestClient

os.environ["EVAL_DB"] = os.path.join(tempfile.gettempdir(), "test_eval_obs.db")
from app.main import app  # noqa: E402

client = TestClient(app)


def test_ci_regression_gate_and_otel_telemetry():
    ok = client.post("/api/eval/run", json={
        "suite_name": "rag-ci",
        "prompt_version": "v1.2",
        "min_faithfulness": 0.6,
        "cases": [{"question": "What is BM25?", "context": "BM25 is a lexical ranking formula.", "answer": "BM25 is a lexical ranking formula."}],
    }).json()
    assert ok["ci_gate"] == "PASS"

    client.post("/api/traces/span", json={"trace_id": "t1", "span_name": "retrieve", "duration_ms": 22.0, "tokens": 40})
    client.post("/api/traces/span", json={"trace_id": "t1", "span_name": "generate", "duration_ms": 180.0, "tokens": 200})
    sum_res = client.get("/api/telemetry/summary").json()
    assert sum_res["spans"] >= 2
    assert sum_res["total_tokens"] >= 240
