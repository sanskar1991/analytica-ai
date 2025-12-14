from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd

from app.core.constants import (
    SEMANTIC_CATEGORY,
    SEMANTIC_DATE,
    SEMANTIC_ID,
    SEMANTIC_METRIC,
    SEMANTIC_TEXT,
)


def build_dataset_summary(
    dataset_name: str,
    n_rows: int,
    n_cols: int,
    column_profiles: list[dict[str, Any]],
) -> str:
    """
    Build a plain-English summary WITHOUT using any LLM.
    This becomes the baseline metadata summary.
    """
    sem_counts = Counter([c.get("semantic_type", "unknown") for c in column_profiles])

    metrics = [c["name"] for c in column_profiles if c.get("semantic_type") == SEMANTIC_METRIC]
    cats = [c["name"] for c in column_profiles if c.get("semantic_type") == SEMANTIC_CATEGORY]
    dates = [c["name"] for c in column_profiles if c.get("semantic_type") == SEMANTIC_DATE]
    ids = [c["name"] for c in column_profiles if c.get("semantic_type") == SEMANTIC_ID]
    texts = [c["name"] for c in column_profiles if c.get("semantic_type") == SEMANTIC_TEXT]

    lines: list[str] = []
    lines.append(f"Dataset '{dataset_name}' contains {n_rows:,} rows and {n_cols:,} columns.")
    lines.append(
        "Inferred column types: "
        + ", ".join([f"{k}={v}" for k, v in sem_counts.items() if v > 0])
        + "."
    )

    if dates:
        lines.append(f"Date/time columns (likely for trends): {', '.join(dates[:5])}" + ("..." if len(dates) > 5 else ""))
    if metrics:
        lines.append(f"Metric columns (numeric measures): {', '.join(metrics[:6])}" + ("..." if len(metrics) > 6 else ""))
    if cats:
        lines.append(f"Category columns (grouping dimensions): {', '.join(cats[:6])}" + ("..." if len(cats) > 6 else ""))
    if ids:
        lines.append(f"Identifier-like columns: {', '.join(ids[:6])}" + ("..." if len(ids) > 6 else ""))
    if texts:
        lines.append(f"Text/freeform columns: {', '.join(texts[:4])}" + ("..." if len(texts) > 4 else ""))

    # Add quick “what you can ask”
    suggestions: list[str] = []
    if metrics and (cats or dates):
        if dates:
            suggestions.append(f"“Show trend of {metrics[0]} over {dates[0]}”")
        if cats:
            suggestions.append(f"“Top {cats[0]} by {metrics[0]}”")
    if len(metrics) >= 2:
        suggestions.append(f"“Is there correlation between {metrics[0]} and {metrics[1]}?”")
    if cats:
        suggestions.append(f"“How many records per {cats[0]}?”")

    if suggestions:
        lines.append("Example questions you can ask: " + " | ".join(suggestions))

    return "\n".join(lines)


def build_tags(column_profiles: list[dict[str, Any]]) -> list[str]:
    """
    Light tags for retrieval (no LLM).
    """
    tags: set[str] = set()
    for c in column_profiles:
        sem = c.get("semantic_type", "unknown")
        if sem and sem != "unknown":
            tags.add(f"has_{sem}")
    return sorted(tags)
