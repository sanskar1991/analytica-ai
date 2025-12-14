from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from app.core.settings import get_settings
from app.services.charts.chart_specs import ChartSpec, validate_chart_spec
from app.utils.file_utils import ensure_dir


def render_matplotlib(
    df: pd.DataFrame,
    spec: ChartSpec,
    filename: str,
) -> Path:
    """
    Render chart using Matplotlib and save as PNG.
    """
    validate_chart_spec(spec, list(df.columns))

    settings = get_settings()
    charts_dir = ensure_dir(settings.artifacts_dir / "charts")
    out_path = charts_dir / f"{filename}.png"

    plt.figure(figsize=(10, 6))

    if spec.chart_type == "line":
        plt.plot(df[spec.x], df[spec.y])
    elif spec.chart_type == "bar":
        plt.bar(df[spec.x], df[spec.y])
    elif spec.chart_type == "scatter":
        plt.scatter(df[spec.x], df[spec.y])
    elif spec.chart_type == "histogram":
        plt.hist(df[spec.x], bins=30)
    elif spec.chart_type == "box":
        plt.boxplot(df[spec.y])
    else:
        raise ValueError(f"Unhandled chart type: {spec.chart_type}")

    if spec.title:
        plt.title(spec.title)
    if spec.x:
        plt.xlabel(spec.x)
    if spec.y:
        plt.ylabel(spec.y)

    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

    return out_path
