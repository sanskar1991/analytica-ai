from __future__ import annotations

import re
from typing import Any

import pandas as pd

from app.core.settings import get_settings

# Very simple heuristics (optional). Off by default.
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b")


def redact_text(s: str) -> str:
    s = EMAIL_RE.sub("[REDACTED_EMAIL]", s)
    s = PHONE_RE.sub("[REDACTED_PHONE]", s)
    return s


def redact_dataframe_sample(df: pd.DataFrame, suspected_columns: list[str] | None = None) -> pd.DataFrame:
    """
    Redact PII-like patterns from a *sample* dataframe before sending to LLM.
    Only runs if ALLOW_PII_REDACTION=true.
    """
    settings = get_settings()
    if not settings.allow_pii_redaction:
        return df

    suspected_columns = suspected_columns or []
    suspected_lower = {c.lower() for c in suspected_columns}

    out = df.copy()
    for col in out.columns:
        col_l = str(col).lower()
        if any(token in col_l for token in suspected_lower) or any(token in col_l for token in {"email", "phone"}):
            out[col] = out[col].astype(str).map(redact_text)
        else:
            # Redact patterns in any text-like column too
            if pd.api.types.is_string_dtype(out[col]):
                out[col] = out[col].astype(str).map(redact_text)

    return out
