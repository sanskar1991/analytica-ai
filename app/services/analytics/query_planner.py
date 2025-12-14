from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.core.errors import BadRequestError

# This is an MVP “planner” that does NOT use LLM yet.
# It converts simple patterns in the user question into structured actions.
# Later: replace/augment with LLM tool-calling (agent).


@dataclass(frozen=True)
class Plan:
    kind: str
    # common fields
    column: Optional[str] = None
    x: Optional[str] = None
    y: Optional[str] = None
    group_by: Optional[str] = None
    agg: Optional[str] = None
    date_col: Optional[str] = None
    freq: Optional[str] = None
    k: int = 10


def plan_from_question(question: str, available_columns: list[str]) -> Plan:
    """
    Very simple heuristic planner (safe + deterministic).
    Examples:
      - "top 10 region" -> top_k(region)
      - "missing values" -> missingness()
      - "correlation between revenue and orders" -> correlation(revenue, orders)
    """
    q = (question or "").strip().lower()
    if not q:
        raise BadRequestError("Question cannot be empty.")

    # missingness
    if "missing" in q or "null" in q:
        return Plan(kind="missingness")

    # correlation
    if "correlation" in q or "corr" in q:
        # attempt to find 2 column mentions
        cols_found = [c for c in available_columns if c.lower() in q]
        if len(cols_found) >= 2:
            return Plan(kind="correlation", x=cols_found[0], y=cols_found[1])
        return Plan(kind="correlation")  # LLM later; for now will error downstream

    # top k
    if q.startswith("top ") or "top " in q:
        # parse "top 10 <col>"
        parts = q.split()
        k = 10
        for i, p in enumerate(parts):
            if p == "top" and i + 1 < len(parts):
                try:
                    k = int(parts[i + 1])
                except Exception:
                    k = 10
        # find any column name in text
        for c in available_columns:
            if c.lower() in q:
                return Plan(kind="top_k", column=c, k=k)
        return Plan(kind="top_k", k=k)

    # describe / summary-ish
    if "summary" in q or "describe" in q or "what does this data contain" in q:
        return Plan(kind="describe")

    # default
    return Plan(kind="describe")
