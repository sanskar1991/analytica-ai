from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from app.core.errors import ForbiddenError

# Keep governance rules centralized and explicit.
ALLOWED_OPERATIONS = {
    "describe",
    "value_counts",
    "groupby_aggregate",
    "time_series_aggregate",
    "correlation",
    "missingness",
    "top_k",
    "filter",
    "sort",
    "limit",
}

ALLOWED_CHARTS = {"line", "bar", "scatter", "histogram", "box"}

DENIED_OPERATIONS = {
    "arbitrary_python",
    "os_access",
    "network_calls",
    "file_read_outside_data_dir",
    "shell_exec",
    "sql_write",
    "drop_table",
    "delete_rows",
}


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reason: str = ""


def check_operation_allowed(op: str) -> PolicyDecision:
    op_n = (op or "").strip().lower()
    if op_n in DENIED_OPERATIONS:
        return PolicyDecision(False, f"Operation '{op_n}' is explicitly denied.")
    if op_n not in ALLOWED_OPERATIONS:
        return PolicyDecision(False, f"Operation '{op_n}' is not allowlisted.")
    return PolicyDecision(True, "Allowed.")


def enforce_operation(op: str) -> None:
    decision = check_operation_allowed(op)
    if not decision.allowed:
        raise ForbiddenError(decision.reason, details={"operation": op})


def enforce_chart_type(chart_type: str) -> None:
    ct = (chart_type or "").strip().lower()
    if ct not in ALLOWED_CHARTS:
        raise ForbiddenError(
            "Chart type is not allowlisted.",
            details={"chart_type": ct, "allowed": sorted(ALLOWED_CHARTS)},
        )


def enforce_columns_exist(cols: Iterable[str], available: list[str]) -> None:
    available_set = set(available)
    missing = [c for c in cols if c and c not in available_set]
    if missing:
        raise ForbiddenError("Unknown column(s) requested.", details={"missing": missing})
