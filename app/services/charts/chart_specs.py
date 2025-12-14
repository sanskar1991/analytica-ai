from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.core.errors import BadRequestError

ALLOWED_CHART_TYPES = {"line", "bar", "scatter", "histogram", "box"}


@dataclass(frozen=True)
class ChartSpec:
    """
    Normalized chart specification after validation.
    """
    chart_type: str
    x: Optional[str] = None
    y: Optional[str] = None
    group_by: Optional[str] = None
    title: Optional[str] = None


def validate_chart_spec(spec: ChartSpec, available_columns: list[str]) -> None:
    if spec.chart_type not in ALLOWED_CHART_TYPES:
        raise BadRequestError(
            "Unsupported chart type.",
            details={"chart_type": spec.chart_type, "allowed": sorted(ALLOWED_CHART_TYPES)},
        )

    for field_name in ("x", "y", "group_by"):
        col = getattr(spec, field_name)
        if col and col not in available_columns:
            raise BadRequestError(
                "Unknown column in chart spec.",
                details={"field": field_name, "column": col},
            )
