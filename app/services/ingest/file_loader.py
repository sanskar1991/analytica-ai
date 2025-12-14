from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

from app.core.constants import ALLOWED_FILE_EXTENSIONS
from app.core.errors import BadRequestError
from app.core.settings import get_settings
from app.utils.file_utils import ensure_within_base, enforce_max_upload_size


def load_dataset_file(file_path: Path, max_rows: Optional[int] = None) -> pd.DataFrame:
    """
    Load a CSV/XLSX file into a pandas DataFrame.

    Safety:
    - File must be within DATA_DIR
    - File must have allowed extension
    - Upload size checked against MAX_UPLOAD_MB
    - Optional row limit for bounded operations
    """
    settings = get_settings()

    file_path = file_path.resolve()
    ensure_within_base(file_path, settings.data_dir.resolve())

    if not file_path.exists():
        raise BadRequestError("File not found.", details={"path": str(file_path)})

    if file_path.suffix.lower() not in ALLOWED_FILE_EXTENSIONS:
        raise BadRequestError(
            "Unsupported file type.",
            details={"path": str(file_path), "ext": file_path.suffix.lower()},
        )

    enforce_max_upload_size(file_path, settings.max_upload_mb)

    try:
        ext = file_path.suffix.lower()
        if ext == ".csv":
            return pd.read_csv(file_path, nrows=max_rows)
        return pd.read_excel(file_path, nrows=max_rows)
    except Exception as e:
        raise BadRequestError(
            "Failed to load dataset file.",
            details={"error": str(e), "path": str(file_path)},
        )
