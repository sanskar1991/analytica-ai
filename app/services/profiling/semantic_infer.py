from __future__ import annotations

import re
from typing import Any

import pandas as pd

from app.core.constants import (
    SEMANTIC_BOOL,
    SEMANTIC_CATEGORY,
    SEMANTIC_DATE,
    SEMANTIC_ID,
    SEMANTIC_METRIC,
    SEMANTIC_TEXT,
    SEMANTIC_UNKNOWN,
)

# Heuristic patterns for IDs and date-like names
_ID_NAME_RE = re.compile(r"(?:^|_)(id|uuid|guid|key)(?:$|_)", re.IGNORECASE)
_DATE_NAME_RE = re.compile(r"(?:^|_)(date|dt|day|month|year|timestamp|time)(?:$|_)", re.IGNORECASE)

# Common metric keywords
_METRIC_HINTS = {
    "amount",
    "revenue",
    "sales",
    "price",
    "cost",
    "profit",
    "qty",
    "quantity",
    "count",
    "score",
    "rating",
    "value",
    "total",
    "balance",
}


def infer_semantic_type(col_name: str, series: pd.Series) -> str:
    """
    Infer a semantic type:
      date | id | metric | category | text | bool | unknown

    Approach:
    - Name-based hints
    - dtype-based rules
    - cardinality checks
    - parseability checks for dates
    """
    name = str(col_name).strip().lower()

    # Bool
    if pd.api.types.is_bool_dtype(series):
        return SEMANTIC_BOOL

    # Date: name hint + parseable
    if _DATE_NAME_RE.search(name):
        if _looks_like_date(series):
            return SEMANTIC_DATE

    # ID: name hint or very high uniqueness
    if _ID_NAME_RE.search(name):
        return SEMANTIC_ID

    non_null = series.dropna()
    n = len(non_null)
    if n == 0:
        return SEMANTIC_UNKNOWN

    unique = non_null.nunique(dropna=True)
    uniqueness_ratio = unique / max(n, 1)

    # If almost all unique and not numeric metric-like -> likely ID/text
    if uniqueness_ratio > 0.98:
        # numeric all-unique columns could be ids; if name hints metrics, keep metric
        if pd.api.types.is_numeric_dtype(series) and any(h in name for h in _METRIC_HINTS):
            return SEMANTIC_METRIC
        return SEMANTIC_ID

    # Numeric: metric vs category
    if pd.api.types.is_numeric_dtype(series):
        if any(h in name for h in _METRIC_HINTS):
            return SEMANTIC_METRIC
        # low cardinality numeric -> category
        if unique <= 20:
            return SEMANTIC_CATEGORY
        return SEMANTIC_METRIC

    # Strings/objects: category vs text vs date
    if pd.api.types.is_string_dtype(series) or pd.api.types.is_object_dtype(series):
        if _looks_like_date(series):
            return SEMANTIC_DATE
        # If small unique count relative to rows -> category
        if unique <= 50 or uniqueness_ratio < 0.2:
            return SEMANTIC_CATEGORY
        # Otherwise, treat as free text
        return SEMANTIC_TEXT

    return SEMANTIC_UNKNOWN


def apply_semantic_inference(column_profiles: list[dict[str, Any]], df: pd.DataFrame) -> list[dict[str, Any]]:
    """
    Mutates (copy) the column_profiles list by setting semantic_type.
    """
    out: list[dict[str, Any]] = []
    for c in column_profiles:
        name = c.get("name", "")
        if name in df.columns:
            sem = infer_semantic_type(name, df[name])
        else:
            sem = SEMANTIC_UNKNOWN
        c2 = dict(c)
        c2["semantic_type"] = sem
        out.append(c2)
    return out


def _looks_like_date(series: pd.Series) -> bool:
    """
    Return True if a column is plausibly date/time.
    """
    s = series.dropna()
    if len(s) == 0:
        return False

    # If dtype is already datetime
    if pd.api.types.is_datetime64_any_dtype(s):
        return True

    # Try parse a small sample
    sample = s.head(30).astype(str)
    parsed = pd.to_datetime(sample, errors="coerce", infer_datetime_format=True)
    ratio = parsed.notna().mean()
    return ratio >= 0.8
