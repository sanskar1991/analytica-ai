from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from app.core.settings import get_settings
from app.db.session import Database

# --- Schema (simple + future-proof) ---
# We store metadata as JSON to move fast. Later we can normalize if needed.

DDL_DATASETS = """
CREATE TABLE IF NOT EXISTS datasets (
    dataset_id TEXT PRIMARY KEY,
    original_filename TEXT NOT NULL,

    file_path TEXT NOT NULL,              -- where the raw uploaded file lives
    processed_path TEXT,                  -- optional processed parquet/csv path

    n_rows INTEGER NOT NULL DEFAULT 0,
    n_cols INTEGER NOT NULL DEFAULT 0,

    metadata_json TEXT NOT NULL DEFAULT '{}',  -- inferred schema, column stats, tags, etc.

    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""

DDL_CHAT_MESSAGES = """
CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL,
    role TEXT NOT NULL,                   -- user/assistant/system
    content TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE
);
"""

DDL_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_chat_dataset_time ON chat_messages(dataset_id, created_at);
"""


def init_db(db: Optional[Database] = None) -> Database:
    """
    Create DB + tables if not exist. Returns a Database instance.
    """
    settings = get_settings()
    db = db or Database(settings.database_url)

    db.execute(DDL_DATASETS)
    db.execute(DDL_CHAT_MESSAGES)
    # indexes may contain multiple statements; run separately for sqlite compatibility
    for stmt in DDL_INDEXES.strip().split(";"):
        s = stmt.strip()
        if s:
            db.execute(s + ";")

    return db


# --- Minimal repository helpers (used later by services) ---

def now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


def upsert_dataset(
    db: Database,
    dataset_id: str,
    original_filename: str,
    file_path: str,
    processed_path: Optional[str],
    n_rows: int,
    n_cols: int,
    metadata: dict[str, Any],
) -> None:
    ts = now_iso()
    meta_json = db.dumps_json(metadata)

    # SQLite UPSERT
    sql = """
    INSERT INTO datasets (dataset_id, original_filename, file_path, processed_path, n_rows, n_cols, metadata_json, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(dataset_id) DO UPDATE SET
        original_filename=excluded.original_filename,
        file_path=excluded.file_path,
        processed_path=excluded.processed_path,
        n_rows=excluded.n_rows,
        n_cols=excluded.n_cols,
        metadata_json=excluded.metadata_json,
        updated_at=excluded.updated_at
    """
    db.execute(sql, [dataset_id, original_filename, file_path, processed_path, n_rows, n_cols, meta_json, ts, ts])


def get_dataset(db: Database, dataset_id: str) -> Optional[dict[str, Any]]:
    row = db.fetchone("SELECT * FROM datasets WHERE dataset_id = ?", [dataset_id])
    if not row:
        return None
    row["metadata"] = db.loads_json(row.get("metadata_json") or "{}")
    return row


def list_datasets(db: Database, limit: int = 50) -> list[dict[str, Any]]:
    rows = db.fetchall(
        "SELECT dataset_id, original_filename, n_rows, n_cols, created_at, updated_at FROM datasets ORDER BY updated_at DESC LIMIT ?",
        [limit],
    )
    return rows


def insert_chat_message(db: Database, dataset_id: str, role: str, content: str) -> int:
    sql = "INSERT INTO chat_messages (dataset_id, role, content, created_at) VALUES (?, ?, ?, ?)"
    return db.execute(sql, [dataset_id, role, content, now_iso()])


def get_chat_history(db: Database, dataset_id: str, limit: int = 20) -> list[dict[str, Any]]:
    return db.fetchall(
        "SELECT role, content, created_at FROM chat_messages WHERE dataset_id = ? ORDER BY id DESC LIMIT ?",
        [dataset_id, limit],
    )
