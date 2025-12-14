from __future__ import annotations

import hashlib


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def md5_text(text: str) -> str:
    # MD5 is not secure for crypto use, but fine for non-security IDs / caching keys.
    return hashlib.md5(text.encode("utf-8")).hexdigest()  # noqa: S324
