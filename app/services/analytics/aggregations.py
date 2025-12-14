from __future__ import annotations

from typing import Any, Optional

import pandas as pd

from app.core.errors import BadRequestError


_ALLOWED_AGGS = {"sum", "mean", "avg", "count", "min", "max"}


def normalize_agg(agg: str) -> str:
    a = (agg or "").strip().lower()
    if a == "avg":
        a = "mean"
    if a not in _ALLOWED_AGGS:
        raise BadRequestError("Unsupported aggregation.", details={"agg": agg, "allowed": sorted(_ALLOWED_AGGS)})
    return a


def groupby_aggregate(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    agg: str,
    limit: int = 200,
) -> list[dict[str, Any]]:
    if group_col not in df.columns:
        raise BadRequestError("Unknown group-by column.", details={"column": group_col})
    if value_col not in df.columns:
        raise BadRequestError("Unknown value column.", details={"column": value_col})

    agg_norm = normalize_agg(agg)
    series = df.groupby(group_col, dropna=False)[value_col].agg(agg_norm).sort_values(ascending=False)
    series = series.head(int(limit))

    out: list[dict[str, Any]] = []
    for idx, val in series.items():
        out.append(
            {
                group_col: (None if pd.isna(idx) else idx),
                f"{agg_norm}_{value_col}": (None if pd.isna(val) else float(val) if _is_number(val) else val),
            }
        )
    return out


def _is_number(x: Any) -> bool:
    try:
        float(x)
        return True
    except Exception:
        return False


def time_series_aggregate(
    df: pd.DataFrame,
    date_col: str,
    value_col: str,
    agg: str,
    freq: str = "D",
    limit: int = 400,
) -> list[dict[str, Any]]:
    if date_col not in df.columns:
        raise BadRequestError("Unknown date column.", details={"column": date_col})
    if value_col not in df.columns:
        raise BadRequestError("Unknown value column.", details={"column": value_col})

    agg_norm = normalize_agg(agg)

    tmp = df[[date_col, value_col]].copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")

    tmp = tmp.dropna(subset=[date_col])
    if tmp.empty:
        raise BadRequestError("No valid dates found in date column.", details={"date_col": date_col})

    tmp = tmp.set_index(date_col)
    res = tmp.resample(freq)[value_col].agg(agg_norm).dropna().head(int(limit))

    return [{"date": idx.isoformat(), f"{agg_norm}_{value_col}": float(val)} for idx, val in res.items()]
