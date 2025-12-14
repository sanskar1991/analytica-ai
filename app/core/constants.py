"""
Project-wide constants (keep stable + reuse across modules).
"""

from __future__ import annotations

# Upload constraints / allowed formats
ALLOWED_CSV_EXTENSIONS = {".csv"}
ALLOWED_EXCEL_EXTENSIONS = {".xlsx", ".xls"}
ALLOWED_FILE_EXTENSIONS = ALLOWED_CSV_EXTENSIONS | ALLOWED_EXCEL_EXTENSIONS

# Common column semantic labels used by the profiler/semantic inference
SEMANTIC_DATE = "date"
SEMANTIC_ID = "id"
SEMANTIC_METRIC = "metric"
SEMANTIC_CATEGORY = "category"
SEMANTIC_TEXT = "text"
SEMANTIC_BOOL = "bool"
SEMANTIC_UNKNOWN = "unknown"

# Default folder names (relative to project root)
DEFAULT_DATA_DIR = "./data"
DEFAULT_ARTIFACTS_DIR = "./artifacts"
DEFAULT_STORAGE_DIR = "./storage"

# Subfolders
UPLOADS_SUBDIR = "uploads"
PROCESSED_SUBDIR = "processed"
SAMPLES_SUBDIR = "samples"

PROFILES_SUBDIR = "profiles"
CHARTS_SUBDIR = "charts"
LOGS_SUBDIR = "logs"

VECTORDB_SUBDIR = "vectordb"
SQLITE_SUBDIR = "sqlite"
