from __future__ import annotations

from typing import Any, Optional

import numpy as np
import pandas as pd

from app.core.errors import BadRequestError
from app.core.settings import get_settings


def profile_columns(df: pd.DataFrame) -> list[dict[str, Any]]:
    """
    Compute basic profiling for each column.
    Returns JSON-friendly list of dicts.

    Notes:
    - Keeps sample_values small
    - Computes numeric stats when applicable
    - Computes top values for categorical-ish columns (bounded)
    """
    if df is None or df.empty and df.columns.size == 0:
        raise BadRequestError("Empty dataframe or no columns to profile.")

    settings = get_settings()
    max_sample = min(10, max(1, settings.max_sample_rows_for_llm))
    top_k = 10

    out: list[dict[str, Any]] = []
    for col in df.columns:
        s = df[col]
        dtype_str = str(s.dtype)

        null_count = int(s.isna().sum())
        non_null_count = int(s.notna().sum())
        unique_count = int(s.nunique(dropna=True))

        sample_values = [v for v in s.dropna().head(max_sample).tolist()]

        item: dict[str, Any] = {
            "name": str(col),
            "dtype": dtype_str,
            "semantic_type": "unknown",  # set later by semantic_infer
            "non_null_count": non_null_count,
            "null_count": null_count,
            "unique_count": unique_count,
            "sample_values": sample_values,
        }

        # Numeric stats
        if pd.api.types.is_numeric_dtype(s):
            s_num = pd.to_numeric(s, errors="coerce")
            item["min_value"] = _safe_float(s_num.min())
            item["max_value"] = _safe_float(s_num.max())
            item["mean_value"] = _safe_float(s_num.mean())

        # Text stats + top values (useful for categories)
        if pd.api.types.is_string_dtype(s) or pd.api.types.is_object_dtype(s):
            s_str = s.dropna().astype(str)
            if len(s_str) > 0:
                item["avg_length"] = _safe_float(s_str.map(len).mean())

                # If low-ish cardinality, top values are informative
                if unique_count <= 2000:
                    vc = s_str.value_counts().head(top_k)
                    item["top_values"] = [(str(idx), int(cnt)) for idx, cnt in vc.items()]

        # Bool stats
        if pd.api.types.is_bool_dtype(s):
            vc = s.value_counts(dropna=False)
            item["top_values"] = [(str(idx), int(cnt)) for idx, cnt in vc.items()]

        out.append(item)

    return out


def _safe_float(x: Any) -> Optional[float]:
    try:
        if x is None or (isinstance(x, float) and np.isnan(x)):
            return None
        return float(x)
    except Exception:
        return None
