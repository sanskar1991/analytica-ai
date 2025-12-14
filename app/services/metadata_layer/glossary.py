from __future__ import annotations

from typing import Any

from app.db import Database
from app.services.metadata_layer.metadata_store import get_metadata, update_metadata


def get_glossary(db: Database, dataset_id: str) -> dict[str, Any]:
    """
    Returns glossary dict:
      {
        "columns": {
          "revenue": {"meaning": "...", "synonyms": [...], "notes": "..."},
          ...
        }
      }
    """
    md = get_metadata(db, dataset_id)
    return md.get("glossary", {}) or {"columns": {}}


def upsert_column_glossary(
    db: Database,
    dataset_id: str,
    column: str,
    meaning: str | None = None,
    synonyms: list[str] | None = None,
    notes: str | None = None,
) -> dict[str, Any]:
    """
    Add/update one column entry in glossary.
    """
    md = get_metadata(db, dataset_id)
    glossary = md.get("glossary", {}) or {"columns": {}}
    columns = glossary.get("columns", {}) or {}

    entry = columns.get(column, {}) or {}
    if meaning is not None:
        entry["meaning"] = meaning
    if synonyms is not None:
        entry["synonyms"] = [s for s in (synonyms or []) if str(s).strip()]
    if notes is not None:
        entry["notes"] = notes

    columns[column] = entry
    glossary["columns"] = columns

    update_metadata(db, dataset_id, {"glossary": glossary})
    return glossary


def set_dataset_glossary(db: Database, dataset_id: str, glossary: dict[str, Any]) -> dict[str, Any]:
    """
    Replace glossary completely.
    """
    update_metadata(db, dataset_id, {"glossary": glossary or {"columns": {}}})
    return glossary or {"columns": {}}
