from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, UploadFile

from app.api.dependencies import get_db
from app.core.constants import ALLOWED_FILE_EXTENSIONS, UPLOADS_SUBDIR
from app.core.errors import BadRequestError
from app.core.settings import get_settings
from app.db import Database
from app.db.models import get_dataset, list_datasets, upsert_dataset
from app.domain.schemas import DatasetCreateResponse, DatasetMetadataSchema
from app.services.ingest.file_loader import load_dataset_file
from app.services.ingest.normalizer import normalize_dataframe_columns
from app.services.profiling.profiler import profile_dataset
from app.services.retrieval.indexer import MetadataIndexer
from app.utils.file_utils import enforce_max_upload_size

router = APIRouter(prefix="/datasets", tags=["datasets"])


def _save_upload_streaming(upload: UploadFile, base_dir: Path) -> tuple[str, Path, str]:
    """
    Save UploadFile to disk and return (dataset_id, saved_path, original_filename).

    - Ensures allowed extension
    - Uses dataset_id as filename to avoid collisions
    """
    original_filename = upload.filename or "uploaded_file"
    ext = Path(original_filename).suffix.lower()

    if ext not in ALLOWED_FILE_EXTENSIONS:
        raise BadRequestError(
            f"Unsupported file type: {ext}. Allowed: {sorted(ALLOWED_FILE_EXTENSIONS)}",
            details={"filename": original_filename},
        )

    uploads_dir = base_dir / UPLOADS_SUBDIR
    uploads_dir.mkdir(parents=True, exist_ok=True)

    dataset_id = str(uuid4())
    saved_path = uploads_dir / f"{dataset_id}{ext}"

    with saved_path.open("wb") as f:
        while True:
            chunk = upload.file.read(1024 * 1024)  # 1MB chunks
            if not chunk:
                break
            f.write(chunk)

    return dataset_id, saved_path, original_filename


@router.post("/upload", response_model=DatasetCreateResponse)
def upload_dataset(
    file: UploadFile = File(...),
    db: Database = Depends(get_db),
) -> DatasetCreateResponse:
    """
    Upload + Profile + Store metadata + Index metadata for retrieval.
    """
    settings = get_settings()

    dataset_id, saved_path, original_filename = _save_upload_streaming(file, settings.data_dir)

    # Enforce upload size after saving (simple and reliable)
    enforce_max_upload_size(saved_path, settings.max_upload_mb)

    # Load dataset (bounded or full) - use max_rows_profile cap later in profiling
    df = load_dataset_file(saved_path)

    # Normalize column names (improves consistency for analytics + prompts)
    df_norm, col_mapping = normalize_dataframe_columns(df)

    # Full profiling (semantic types + summary + tags)
    prof = profile_dataset(df_norm, dataset_name=original_filename)

    # Build metadata JSON to store
    metadata = {
        "n_rows": prof.n_rows,
        "n_cols": prof.n_cols,
        "columns": prof.columns,          # includes semantic_type
        "summary": prof.summary,          # non-LLM baseline summary
        "tags": prof.tags,
        "column_mapping": col_mapping,    # original -> normalized
    }

    # Persist dataset record + metadata
    upsert_dataset(
        db=db,
        dataset_id=dataset_id,
        original_filename=original_filename,
        file_path=str(saved_path),
        processed_path=None,
        n_rows=prof.n_rows,
        n_cols=prof.n_cols,
        metadata=metadata,
    )

    # Index metadata into vector store (for retrieval later)
    try:
        indexer = MetadataIndexer()
        indexer.index_metadata(dataset_id=dataset_id, metadata=metadata, reset=True)
    except Exception:
        # Indexing is helpful but not required for MVP upload success
        pass

    return DatasetCreateResponse(dataset_id=dataset_id, message="Dataset uploaded, profiled, and indexed.")


@router.get("", response_model=list[dict])
def list_all_datasets(
    limit: int = 50,
    db: Database = Depends(get_db),
) -> list[dict]:
    return list_datasets(db, limit=limit)


@router.get("/{dataset_id}", response_model=DatasetMetadataSchema)
def get_dataset_metadata(
    dataset_id: str,
    db: Database = Depends(get_db),
) -> DatasetMetadataSchema:
    row = get_dataset(db, dataset_id)
    if not row:
        raise BadRequestError("Dataset not found.", details={"dataset_id": dataset_id})

    md = row.get("metadata", {}) or {}

    return DatasetMetadataSchema(
        dataset_id=row["dataset_id"],
        original_filename=row["original_filename"],
        n_rows=int(row.get("n_rows", 0)),
        n_cols=int(row.get("n_cols", 0)),
        columns=md.get("columns", []),
        summary=md.get("summary", ""),
        tags=md.get("tags", []),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
