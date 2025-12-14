from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import duckdb
import pandas as pd

from app.core.errors import BadRequestError
from app.utils.file_utils import ensure_within_base


@dataclass(frozen=True)
class DuckDBResult:
    rows: list[dict[str, Any]]
    columns: list[str]
    row_count: int


class DuckDBEngine:
    """
    DuckDB analytics engine for local files.

    Supports:
    - reading CSV/XLSX (XLSX via pandas -> temp view)
    - safe, parameterized query templates
    """

    def __init__(self, base_data_dir: Path):
        self.base_data_dir = base_data_dir.resolve()

    def _check_path(self, file_path: Path) -> Path:
        fp = file_path.resolve()
        ensure_within_base(fp, self.base_data_dir)
        if not fp.exists():
            raise BadRequestError("Dataset file not found.", details={"path": str(fp)})
        return fp

    def describe(self, df: pd.DataFrame) -> dict[str, Any]:
        """
        Simple describe output as JSON-friendly dict.
        """
        try:
            desc = df.describe(include="all").fillna("").to_dict()
            return {"describe": desc}
        except Exception as e:
            raise BadRequestError("Failed to describe dataframe.", details={"error": str(e)})

    def query_csv(
        self,
        csv_path: Path,
        sql: str,
        params: Optional[dict[str, Any]] = None,
        limit: int = 200,
    ) -> DuckDBResult:
        """
        Run a SQL query against a CSV file using DuckDB `read_csv_auto`.
        IMPORTANT: SQL must be generated from allowlisted templates (not raw user SQL).
        """
        csv_path = self._check_path(csv_path)

        # Safety: limit enforced
        final_sql = f"""
        WITH src AS (SELECT * FROM read_csv_auto('{str(csv_path).replace("'", "''")}'))
        {sql}
        LIMIT {int(limit)}
        """

        con = duckdb.connect(database=":memory:")
        try:
            if params:
                # DuckDB supports named params via python binding
                df = con.execute(final_sql, params).df()
            else:
                df = con.execute(final_sql).df()

            rows = df.to_dict(orient="records")
            return DuckDBResult(rows=rows, columns=list(df.columns), row_count=len(rows))
        except Exception as e:
            raise BadRequestError("DuckDB query failed.", details={"error": str(e), "sql": sql})
        finally:
            con.close()

    def load_csv(self, csv_path: Path, max_rows: Optional[int] = None) -> pd.DataFrame:
        """
        Load a CSV into pandas (bounded).
        """
        csv_path = self._check_path(csv_path)
        try:
            if max_rows:
                return pd.read_csv(csv_path, nrows=int(max_rows))
            return pd.read_csv(csv_path)
        except Exception as e:
            raise BadRequestError("Failed to read CSV.", details={"error": str(e), "path": str(csv_path)})
