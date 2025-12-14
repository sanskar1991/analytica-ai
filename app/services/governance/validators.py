from __future__ import annotations

from dataclasses import asdict
from typing import Any, Optional

from app.core.errors import BadRequestError, ForbiddenError
from app.services.governance.policy import enforce_chart_type, enforce_columns_exist, enforce_operation


def validate_top_k(column: Optional[str], available_columns: list[str], k: int) -> None:
    enforce_operation("top_k")
    if not column:
        raise BadRequestError("top_k requires a column.")
    enforce_columns_exist([column], available_columns)
    if k <= 0 or k > 1000:
        raise BadRequestError("k must be between 1 and 1000.", details={"k": k})


def validate_correlation(x: Optional[str], y: Optional[str], available_columns: list[str]) -> None:
    enforce_operation("correlation")
    if not x or not y:
        raise BadRequestError("correlation requires both x and y columns.")
    enforce_columns_exist([x, y], available_columns)


def validate_groupby(
    group_by: Optional[str],
    value_col: Optional[str],
    agg: Optional[str],
    available_columns: list[str],
) -> None:
    enforce_operation("groupby_aggregate")
    if not group_by or not value_col or not agg:
        raise BadRequestError("groupby_aggregate requires group_by, value_col, and agg.")
    enforce_columns_exist([group_by, value_col], available_columns)


def validate_time_series(
    date_col: Optional[str],
    value_col: Optional[str],
    agg: Optional[str],
    freq: Optional[str],
    available_columns: list[str],
) -> None:
    enforce_operation("time_series_aggregate")
    if not date_col or not value_col or not agg:
        raise BadRequestError("time_series_aggregate requires date_col, value_col, and agg.")
    enforce_columns_exist([date_col, value_col], available_columns)
    if freq and freq not in {"D", "W", "M"}:
        raise BadRequestError("Unsupported frequency. Use D, W, or M.", details={"freq": freq})


def validate_chart_request(chart_type: str, x: Optional[str], y: Optional[str], group_by: Optional[str], available_columns: list[str]) -> None:
    enforce_chart_type(chart_type)
    # Histogram can have only x, box can have only y; keep permissive but validate existing cols
    cols = [c for c in [x, y, group_by] if c]
    enforce_columns_exist(cols, available_columns)


def validate_safe_sql(sql: str) -> None:
    """
    If we ever allow a small subset of SQL, validate it here.
    For now, we do NOT accept raw SQL from users/LLMs.
    """
    raise ForbiddenError("Raw SQL is not allowed. Use allowlisted operations instead.")
