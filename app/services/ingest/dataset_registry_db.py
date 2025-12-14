from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from app.core.errors import NotFoundError
from app.db import Database
from app.db.models import get_dataset, upsert_dataset


def save_dataset_record(
    db: Database,
    dataset_id: str,
    original_filename: str,
    file_path: Path,
    processed_path: Optional[Path],
    n_rows: int,
    n_cols: int,
    metadata: dict[str, Any],
) -> None:
    """
    Save/update dataset record in DB.
    """
    upsert_dataset(
        db=db,
        dataset_id=dataset_id,
        original_filename=original_filename,
        file_path=str(file_path),
        processed_path=str(processed_path) if processed_path else None,
        n_rows=n_rows,
        n_cols=n_cols,
        metadata=metadata,
    )


def require_dataset(db: Database, dataset_id: str) -> dict[str, Any]:
    """
    Fetch dataset or raise.
    """
    row = get_dataset(db, dataset_id)
    if not row:
        raise NotFoundError("Dataset not found.", details={"dataset_id": dataset_id})
    return row
