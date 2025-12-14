from __future__ import annotations

import re
from typing import Dict, Tuple

import pandas as pd

from app.core.errors import BadRequestError


_COL_RE = re.compile(r"[^a-zA-Z0-9_]+")


def normalize_column_name(name: str) -> str:
    """
    Normalize a column name to a simple, consistent form:
    - lowercase
    - spaces/special chars -> underscore
    - collapse multiple underscores
    """
    s = str(name).strip().lower()
    s = _COL_RE.sub("_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s or "col"


def normalize_dataframe_columns(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """
    Returns (df_copy_with_normalized_columns, mapping original->normalized)

    Ensures uniqueness by suffixing duplicates:
      revenue, revenue -> revenue, revenue_2
    """
    if df is None or df.empty and df.columns.size == 0:
        raise BadRequestError("Empty dataframe or no columns to normalize.")

    mapping: Dict[str, str] = {}
    seen: Dict[str, int] = {}

    new_cols = []
    for col in df.columns:
        orig = str(col)
        base = normalize_column_name(orig)
        if base in seen:
            seen[base] += 1
            base = f"{base}_{seen[base]}"
        else:
            seen[base] = 1
        mapping[orig] = base
        new_cols.append(base)

    out = df.copy()
    out.columns = new_cols
    return out, mapping
