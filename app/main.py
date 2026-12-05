import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, List

from .engine import evaluate_suite, init_db, record_span, telemetry_summary

DB_PATH = os.environ.get("EVAL_DB", os.path.join(os.path.dirname(os.path.dirname(__file__)), "eval_obs.db"))
FRONTEND_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "index.html")

app = FastAPI(title="LLM Evaluation & Observability Platform", version="1.0.0")
init_db(DB_PATH)


class EvalIn(BaseModel):
    suite_name: str = "rag-regression"
    prompt_version: str = "v1.0"
    min_faithfulness: float = 0.5
    cases: List[Dict[str, str]]


class SpanIn(BaseModel):
    trace_id: str
    span_name: str
    duration_ms: float
    tokens: int


@app.get("/")
def home():
    return FileResponse(FRONTEND_PATH)


@app.post("/api/eval/run")
def run_eval(req: EvalIn):
    return evaluate_suite(DB_PATH, req.suite_name, req.prompt_version, req.cases, req.min_faithfulness)


@app.post("/api/traces/span")
def log_span(req: SpanIn):
    return record_span(DB_PATH, req.trace_id, req.span_name, req.duration_ms, req.tokens)


@app.get("/api/telemetry/summary")
def summary():
    return telemetry_summary(DB_PATH)
