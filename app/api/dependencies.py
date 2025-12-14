from __future__ import annotations

from functools import lru_cache

from app.core.settings import get_settings
from app.db import Database, init_db


@lru_cache(maxsize=1)
def get_db() -> Database:
    """
    Singleton DB instance for the API process.
    """
    settings = get_settings()
    db = Database(settings.database_url)
    init_db(db)
    return db
