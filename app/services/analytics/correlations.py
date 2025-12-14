from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from app.core.errors import BadRequestError


def correlation(df: pd.DataFrame, x: str, y: str, method: str = "pearson") -> dict[str, Any]:
    if x not in df.columns or y not in df.columns:
        raise BadRequestError("Unknown column(s).", details={"x": x, "y": y})

    method = (method or "pearson").strip().lower()
    if method not in {"pearson", "spearman", "kendall"}:
        raise BadRequestError("Unsupported correlation method.", details={"method": method})

    x_s = pd.to_numeric(df[x], errors="coerce")
    y_s = pd.to_numeric(df[y], errors="coerce")

    tmp = pd.DataFrame({"x": x_s, "y": y_s}).dropna()
    if len(tmp) < 3:
        raise BadRequestError(
            "Not enough numeric data points to compute correlation.",
            details={"rows_after_dropna": int(len(tmp))},
        )

    corr = float(tmp["x"].corr(tmp["y"], method=method))
    return {
        "x": x,
        "y": y,
        "method": method,
        "correlation": corr,
        "n": int(len(tmp)),
    }


def correlation_matrix(df: pd.DataFrame, max_cols: int = 20) -> dict[str, Any]:
    """
    Returns a compact correlation matrix for numeric columns only.
    """
    num = df.select_dtypes(include=[np.number])
    cols = list(num.columns)[: int(max_cols)]
    num = num[cols]
    if num.shape[1] < 2:
        raise BadRequestError("Need at least 2 numeric columns for correlation matrix.")
    mat = num.corr().round(4).fillna(0.0)
    return {"columns": cols, "matrix": mat.values.tolist()}
