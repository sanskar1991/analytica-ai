from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import pandas as pd

from app.core.errors import BadRequestError
from app.utils.file_utils import ensure_within_base


@dataclass(frozen=True)
class PandasResult:
    data: Any
    meta: dict[str, Any]


class PandasEngine:
    """
    Pandas analytics engine (fallback / convenience).
    """

    def __init__(self, base_data_dir: Path):
        self.base_data_dir = base_data_dir.resolve()

    def _check_path(self, file_path: Path) -> Path:
        fp = file_path.resolve()
        ensure_within_base(fp, self.base_data_dir)
        if not fp.exists():
            raise BadRequestError("Dataset file not found.", details={"path": str(fp)})
        return fp

    def load(self, file_path: Path, max_rows: Optional[int] = None) -> pd.DataFrame:
        file_path = self._check_path(file_path)
        try:
            ext = file_path.suffix.lower()
            if ext == ".csv":
                return pd.read_csv(file_path, nrows=max_rows)
            if ext in {".xlsx", ".xls"}:
                return pd.read_excel(file_path, nrows=max_rows)
            raise BadRequestError("Unsupported file type for pandas load.", details={"ext": ext})
        except Exception as e:
            raise BadRequestError("Failed to load dataset.", details={"error": str(e), "path": str(file_path)})

    def top_k(self, df: pd.DataFrame, column: str, k: int = 10) -> PandasResult:
        if column not in df.columns:
            raise BadRequestError("Unknown column.", details={"column": column})
        vc = df[column].value_counts(dropna=False).head(int(k))
        data = [{"value": (None if pd.isna(idx) else idx), "count": int(cnt)} for idx, cnt in vc.items()]
        return PandasResult(data=data, meta={"column": column, "k": int(k)})

    def missingness(self, df: pd.DataFrame) -> PandasResult:
        miss = df.isna().sum().sort_values(ascending=False)
        data = [{"column": c, "missing": int(miss[c])} for c in miss.index]
        return PandasResult(data=data, meta={"n_rows": int(len(df))})
