from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from app.core.errors import NotFoundError
from app.db import Database
from app.db.models import get_dataset, upsert_dataset


def get_metadata(db: Database, dataset_id: str) -> dict[str, Any]:
    row = get_dataset(db, dataset_id)
    if not row:
        raise NotFoundError("Dataset not found.", details={"dataset_id": dataset_id})
    return row.get("metadata", {}) or {}


def update_metadata(
    db: Database,
    dataset_id: str,
    patch: dict[str, Any],
) -> dict[str, Any]:
    """
    Merge-patch dataset metadata JSON in DB.

    - Reads existing metadata
    - Applies shallow merge (top-level keys)
    - Writes back using dataset upsert (keeps existing file info)
    """
    row = get_dataset(db, dataset_id)
    if not row:
        raise NotFoundError("Dataset not found.", details={"dataset_id": dataset_id})

    current = row.get("metadata", {}) or {}
    merged = {**current, **(patch or {})}

    upsert_dataset(
        db=db,
        dataset_id=row["dataset_id"],
        original_filename=row["original_filename"],
        file_path=row["file_path"],
        processed_path=row.get("processed_path"),
        n_rows=int(row.get("n_rows", 0)),
        n_cols=int(row.get("n_cols", 0)),
        metadata=merged,
    )

    return merged


def set_metadata(
    db: Database,
    dataset_id: str,
    metadata: dict[str, Any],
) -> dict[str, Any]:
    """
    Replace metadata JSON completely.
    """
    row = get_dataset(db, dataset_id)
    if not row:
        raise NotFoundError("Dataset not found.", details={"dataset_id": dataset_id})

    upsert_dataset(
        db=db,
        dataset_id=row["dataset_id"],
        original_filename=row["original_filename"],
        file_path=row["file_path"],
        processed_path=row.get("processed_path"),
        n_rows=int(row.get("n_rows", 0)),
        n_cols=int(row.get("n_cols", 0)),
        metadata=metadata or {},
    )
    return metadata or {}


def add_tags(db: Database, dataset_id: str, tags: list[str]) -> list[str]:
    """
    Add unique tags to metadata.tags.
    """
    md = get_metadata(db, dataset_id)
    existing = md.get("tags", []) or []
    merged = sorted(set([str(t).strip() for t in existing + (tags or []) if str(t).strip()]))
    update_metadata(db, dataset_id, {"tags": merged})
    return merged


def set_summary(db: Database, dataset_id: str, summary: str) -> str:
    """
    Store dataset summary.
    """
    update_metadata(db, dataset_id, {"summary": summary or ""})
    return summary or ""


def touch_updated_at(db: Database, dataset_id: str) -> None:
    """
    For future use: if we normalize DB schema later.
    Currently upsert already updates updated_at.
    """
    _ = dataset_id
    _ = db
