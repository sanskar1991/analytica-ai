from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Optional

from app.core.errors import BadRequestError


@dataclass(frozen=True)
class LLMPlan:
    """
    Normalized LLM output (after parsing + validation).
    """
    intent: str
    analysis: str
    operations: list[dict[str, Any]]
    final_answer: str
    assumptions: list[str]
    chart_spec: Optional[dict[str, Any]] = None
    raw_text: str = ""


_ALLOWED_INTENTS = {"answer_only", "compute", "chart", "compute_and_chart", "unknown"}


def parse_llm_json(text: str) -> dict[str, Any]:
    """
    Robust-ish JSON extraction.
    Handles cases where model wraps JSON in markdown fences or extra text.
    """
    if not text or not text.strip():
        raise BadRequestError("LLM returned empty response.")

    t = text.strip()

    # Remove markdown fences if present
    if t.startswith("```"):
        t = t.strip("`")
        # Some models use ```json
        t = t.replace("json", "", 1).strip()

    # If still not valid JSON, try to extract first {...} block
    if not _looks_like_json(t):
        start = t.find("{")
        end = t.rfind("}")
        if start != -1 and end != -1 and end > start:
            t = t[start : end + 1]

    try:
        return json.loads(t)
    except Exception as e:
        raise BadRequestError(
            "Failed to parse LLM JSON output.",
            details={"error": str(e), "raw": text[:2000]},
        )


def normalize_plan(obj: dict[str, Any], raw_text: str) -> LLMPlan:
    intent = str(obj.get("intent", "unknown")).strip()
    if intent not in _ALLOWED_INTENTS:
        intent = "unknown"

    analysis = str(obj.get("analysis", "")).strip()
    final_answer = str(obj.get("final_answer", "")).strip()

    assumptions = obj.get("assumptions", [])
    if not isinstance(assumptions, list):
        assumptions = [str(assumptions)]

    operations = obj.get("operations", [])
    if operations is None:
        operations = []
    if not isinstance(operations, list):
        # allow a single dict or string
        operations = [operations]

    # Normalize operations into dicts with at least {"op": "..."}
    norm_ops: list[dict[str, Any]] = []
    for op in operations:
        if isinstance(op, str):
            norm_ops.append({"op": op})
        elif isinstance(op, dict):
            # accept either {"op": "..."} or {"name": "..."}
            if "op" not in op and "name" in op:
                op = {**op, "op": op.get("name")}
            norm_ops.append(op)
        else:
            norm_ops.append({"op": str(op)})

    chart_spec = obj.get("chart_spec", None)
    if chart_spec is not None and not isinstance(chart_spec, dict):
        chart_spec = None

    return LLMPlan(
        intent=intent,
        analysis=analysis,
        operations=norm_ops,
        final_answer=final_answer,
        assumptions=[str(a) for a in assumptions if str(a).strip()],
        chart_spec=chart_spec,
        raw_text=raw_text,
    )


def _looks_like_json(s: str) -> bool:
    s = s.strip()
    return s.startswith("{") and s.endswith("}")
