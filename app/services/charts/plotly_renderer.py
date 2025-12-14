from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px

from app.core.settings import get_settings
from app.services.charts.chart_specs import ChartSpec, validate_chart_spec
from app.utils.file_utils import ensure_dir


def render_plotly(
    df: pd.DataFrame,
    spec: ChartSpec,
    filename: str,
) -> Path:
    """
    Render chart using Plotly and save as HTML.
    """
    validate_chart_spec(spec, list(df.columns))

    settings = get_settings()
    charts_dir = ensure_dir(settings.artifacts_dir / "charts")
    out_path = charts_dir / f"{filename}.html"

    fig = _build_plotly_figure(df, spec)
    fig.write_html(out_path)

    return out_path


def _build_plotly_figure(df: pd.DataFrame, spec: ChartSpec):
    if spec.chart_type == "line":
        return px.line(df, x=spec.x, y=spec.y, color=spec.group_by, title=spec.title)

    if spec.chart_type == "bar":
        return px.bar(df, x=spec.x, y=spec.y, color=spec.group_by, title=spec.title)

    if spec.chart_type == "scatter":
        return px.scatter(df, x=spec.x, y=spec.y, color=spec.group_by, title=spec.title)

    if spec.chart_type == "histogram":
        return px.histogram(df, x=spec.x, color=spec.group_by, title=spec.title)

    if spec.chart_type == "box":
        return px.box(df, x=spec.x, y=spec.y, color=spec.group_by, title=spec.title)

    raise ValueError(f"Unhandled chart type: {spec.chart_type}")
