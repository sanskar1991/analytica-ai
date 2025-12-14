"""
Logging setup.

- Defaults to a sensible console + file logger.
- If PyYAML is installed, it can also load configs/logging.yaml (optional).
"""

from __future__ import annotations

import logging
import logging.config
import os
from pathlib import Path
from typing import Any, Optional

from .settings import get_settings


def _ensure_log_dir() -> Path:
    s = get_settings()
    log_dir = s.artifacts_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir


def configure_logging(config_yaml_path: str = "configs/logging.yaml") -> None:
    """
    Configure logging once at startup.

    Strategy:
    1) If configs/logging.yaml exists AND PyYAML is available -> load it.
    2) Else -> fallback to basic console+file logging.
    """
    settings = get_settings()
    log_dir = _ensure_log_dir()
    log_file = log_dir / "app.log"

    yaml_path = Path(config_yaml_path)

    if yaml_path.exists():
        try:
            import yaml  # type: ignore

            with yaml_path.open("r", encoding="utf-8") as f:
                cfg: dict[str, Any] = yaml.safe_load(f) or {}

            # Ensure file path exists even if yaml uses env-var filename
            # If yaml doesn't specify file handler path, we still fallback to our default.
            logging.config.dictConfig(cfg)
            logging.getLogger(__name__).info("Logging configured from %s", yaml_path)
            return
        except Exception:
            # Fall back silently to basic config
            pass

    # Fallback basic config (no extra dependencies)
    level = getattr(logging, settings.log_level.upper(), logging.INFO)

    # Clear existing handlers (uvicorn may attach its own in dev)
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)

    fmt = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

    console = logging.StreamHandler()
    console.setLevel(level)
    console.setFormatter(logging.Formatter(fmt))

    file_handler = logging.FileHandler(str(log_file), encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(logging.Formatter(fmt))

    root.setLevel(level)
    root.addHandler(console)
    root.addHandler(file_handler)

    logging.getLogger(__name__).info(
        "Logging configured (fallback). level=%s log_file=%s",
        settings.log_level.upper(),
        log_file,
    )


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Standard logger accessor.
    """
    return logging.getLogger(name if name else __name__)
