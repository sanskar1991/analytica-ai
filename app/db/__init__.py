"""
DB layer (dev-first):

- Uses SQLite via sqlite3 (no SQLAlchemy/Alembic yet).
- Stores dataset registry + metadata JSON + (later) chat history.

If you want Postgres later, we can swap this layer cleanly.
"""

from .models import init_db
from .session import Database

__all__ = ["Database", "init_db"]
