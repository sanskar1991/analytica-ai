from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable, Iterator, Optional

from app.core.errors import ConfigurationError


class Database:
    """
    Thin SQLite wrapper.

    - Safe default: foreign keys ON
    - Row factory: dict-like rows
    - Simple helpers for execute/query
    """

    def __init__(self, database_url: str):
        self.database_url = database_url
        self.db_path = self._parse_sqlite_path(database_url)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _parse_sqlite_path(database_url: str) -> Path:
        # Expect: sqlite:///./storage/sqlite/app.db  OR sqlite:////abs/path/app.db
        if not database_url.startswith("sqlite:///"):
            raise ConfigurationError(
                "Only sqlite is supported in dev right now.",
                details={"database_url": database_url},
            )

        path_str = database_url.replace("sqlite:///", "", 1)
        return Path(path_str).resolve()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path))
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def execute(self, sql: str, params: Optional[Iterable[Any]] = None) -> int:
        """
        Execute a statement and return lastrowid when applicable (else 0).
        """
        params = params or []
        with self.connect() as conn:
            cur = conn.execute(sql, list(params))
            return int(cur.lastrowid or 0)

    def executemany(self, sql: str, seq_of_params: list[Iterable[Any]]) -> None:
        with self.connect() as conn:
            conn.executemany(sql, [list(p) for p in seq_of_params])

    def fetchone(self, sql: str, params: Optional[Iterable[Any]] = None) -> Optional[dict[str, Any]]:
        params = params or []
        with self.connect() as conn:
            cur = conn.execute(sql, list(params))
            row = cur.fetchone()
            return dict(row) if row else None

    def fetchall(self, sql: str, params: Optional[Iterable[Any]] = None) -> list[dict[str, Any]]:
        params = params or []
        with self.connect() as conn:
            cur = conn.execute(sql, list(params))
            rows = cur.fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def dumps_json(obj: Any) -> str:
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))

    @staticmethod
    def loads_json(s: str) -> Any:
        return json.loads(s)
