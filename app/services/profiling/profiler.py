from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

import pandas as pd

from app.core.settings import get_settings
from app.services.profiling.column_stats import profile_columns
from app.services.profiling.semantic_infer import apply_semantic_inference
from app.services.profiling.summary_builder import build_dataset_summary, build_tags


@dataclass(frozen=True)
class ProfilingOutput:
    n_rows: int
    n_cols: int
    columns: list[dict[str, Any]]
    summary: str
    tags: list[str]


def profile_dataset(
    df: pd.DataFrame,
    dataset_name: str = "dataset",
) -> ProfilingOutput:
    """
    Full profiling pipeline:
    1) column stats
    2) semantic inference
    3) summary + tags
    """
    settings = get_settings()

    # Optionally cap profiling rows for speed/memory
    if settings.max_rows_profile and len(df) > settings.max_rows_profile:
        df = df.head(settings.max_rows_profile)

    n_rows, n_cols = int(df.shape[0]), int(df.shape[1])

    col_profiles = profile_columns(df)
    col_profiles = apply_semantic_inference(col_profiles, df)

    summary = build_dataset_summary(dataset_name, n_rows, n_cols, col_profiles)
    tags = build_tags(col_profiles)

    return ProfilingOutput(
        n_rows=n_rows,
        n_cols=n_cols,
        columns=col_profiles,
        summary=summary,
        tags=tags,
    )
