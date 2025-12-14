"""
Lightweight settings loader.

Why not pydantic-settings?
- Keeping dependencies minimal and beginner-friendly.
- We already have python-dotenv; env vars are enough for now.

Later, we can replace this with pydantic-settings if you want stricter validation.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from .constants import (
    DEFAULT_ARTIFACTS_DIR,
    DEFAULT_DATA_DIR,
    DEFAULT_STORAGE_DIR,
)

# Load .env automatically (safe in dev)
load_dotenv()


def _env_str(name: str, default: str) -> str:
    val = os.getenv(name)
    return val if val is not None and val != "" else default


def _env_int(name: str, default: int) -> int:
    val = os.getenv(name)
    if val is None or val == "":
        return default
    try:
        return int(val)
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None or val == "":
        return default
    return val.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    # App
    app_name: str
    env: str
    log_level: str

    # Server
    host: str
    port: int

    # Paths
    data_dir: Path
    artifacts_dir: Path
    storage_dir: Path

    # DB
    database_url: str

    # LLM (free/local)
    llm_provider: str
    ollama_base_url: str
    ollama_model: str
    llamacpp_base_url: str
    llamacpp_model: str

    # Embeddings / vector db
    embedding_model: str
    vector_backend: str
    chroma_persist_dir: Path

    # Limits / governance
    max_upload_mb: int
    max_rows_profile: int
    max_sample_rows_for_llm: int
    allow_pii_redaction: bool


_SETTINGS: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Singleton accessor (avoid re-parsing env/config everywhere).
    """
    global _SETTINGS
    if _SETTINGS is not None:
        return _SETTINGS

    data_dir = Path(_env_str("DATA_DIR", DEFAULT_DATA_DIR))
    artifacts_dir = Path(_env_str("ARTIFACTS_DIR", DEFAULT_ARTIFACTS_DIR))
    storage_dir = Path(_env_str("STORAGE_DIR", DEFAULT_STORAGE_DIR))

    chroma_dir = Path(_env_str("CHROMA_PERSIST_DIR", str(storage_dir / "vectordb" / "chroma")))

    _SETTINGS = Settings(
        # App
        app_name=_env_str("APP_NAME", "llm-conversational-analytics"),
        env=_env_str("ENV", "dev"),
        log_level=_env_str("LOG_LEVEL", "INFO"),
        # Server
        host=_env_str("HOST", "0.0.0.0"),
        port=_env_int("PORT", 8000),
        # Paths
        data_dir=data_dir,
        artifacts_dir=artifacts_dir,
        storage_dir=storage_dir,
        # DB
        database_url=_env_str("DATABASE_URL", f"sqlite:///{storage_dir}/sqlite/app.db"),
        # LLM
        llm_provider=_env_str("LLM_PROVIDER", "ollama"),
        ollama_base_url=_env_str("OLLAMA_BASE_URL", "http://localhost:11434"),
        ollama_model=_env_str("OLLAMA_MODEL", "llama3.1:8b"),
        llamacpp_base_url=_env_str("LLAMACPP_BASE_URL", "http://localhost:8080"),
        llamacpp_model=_env_str("LLAMACPP_MODEL", "local-model"),
        # Embeddings / vectordb
        embedding_model=_env_str("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
        vector_backend=_env_str("VECTOR_BACKEND", "chroma"),
        chroma_persist_dir=chroma_dir,
        # Limits / governance
        max_upload_mb=_env_int("MAX_UPLOAD_MB", 50),
        max_rows_profile=_env_int("MAX_ROWS_PROFILE", 200000),
        max_sample_rows_for_llm=_env_int("MAX_SAMPLE_ROWS_FOR_LLM", 50),
        allow_pii_redaction=_env_bool("ALLOW_PII_REDACTION", False),
    )

    return _SETTINGS
