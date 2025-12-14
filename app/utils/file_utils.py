from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Iterable

from app.core.errors import BadRequestError


def ensure_dir(path: Path) -> Path:
    """
    Ensure a directory exists and return it.
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


def safe_filename(name: str) -> str:
    """
    Basic filename sanitizer.
    Keeps alnum, dash, underscore, dot. Replaces others with underscore.
    """
    cleaned = "".join(ch if (ch.isalnum() or ch in {"-", "_", "."}) else "_" for ch in name)
    return cleaned.strip("_") or "file"


def file_size_mb(path: Path) -> float:
    return path.stat().st_size / (1024 * 1024)


def enforce_max_upload_size(path: Path, max_mb: int) -> None:
    size = file_size_mb(path)
    if size > max_mb:
        raise BadRequestError(
            f"File too large: {size:.2f} MB (max allowed: {max_mb} MB)",
            details={"size_mb": size, "max_mb": max_mb, "path": str(path)},
        )


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """
    Compute sha256 for a file (streaming).
    """
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def ensure_within_base(path: Path, base_dir: Path) -> None:
    """
    Prevent path traversal: ensure 'path' is within 'base_dir'.
    """
    base = base_dir.resolve()
    p = path.resolve()
    if base not in p.parents and p != base:
        raise BadRequestError(
            "Unsafe file path (outside allowed base directory).",
            details={"path": str(p), "base_dir": str(base)},
        )


def find_files_by_ext(root: Path, extensions: Iterable[str]) -> list[Path]:
    exts = {e.lower() for e in extensions}
    if not root.exists():
        return []
    return [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts]
