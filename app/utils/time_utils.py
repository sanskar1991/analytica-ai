from __future__ import annotations

from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_now_iso() -> str:
    """
    ISO timestamp with Z suffix.
    """
    return utc_now().replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso_z(s: str) -> datetime:
    """
    Parse timestamps like: 2025-01-01T10:00:00Z
    """
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    return datetime.fromisoformat(s)
