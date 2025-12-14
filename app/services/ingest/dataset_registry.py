from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from app.core.constants import UPLOADS_SUBDIR
from app.core.errors import BadRequestError
from app.core.settings import get_settings
from app.utils.file_utils import ensure_dir, safe_filename


@dataclass(frozen=True)
class RegisteredFile:
    dataset_id: str
    original_filename: str
    saved_path: Path


def register_uploaded_file(original_filename: str, file_bytes: bytes) -> RegisteredFile:
    """
    Registers an uploaded file by writing it to data/uploads with a dataset_id prefix.
    Intended for use by services (not FastAPI UploadFile streaming).
    """
    settings = get_settings()
    uploads_dir = ensure_dir(settings.data_dir / UPLOADS_SUBDIR)

    original_filename = original_filename or "uploaded_file"
    clean_name = safe_filename(original_filename)
    ext = Path(clean_name).suffix.lower()

    if not ext:
        raise BadRequestError("Uploaded filename has no extension.", details={"filename": original_filename})

    dataset_id = str(uuid4())
    saved_path = uploads_dir / f"{dataset_id}{ext}"

    saved_path.write_bytes(file_bytes)

    return RegisteredFile(dataset_id=dataset_id, original_filename=original_filename, saved_path=saved_path)
