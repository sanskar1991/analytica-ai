"""
Custom exceptions for consistent error handling across the app.

These are intentionally simple. The API layer (later) can map them to HTTP responses.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class AppError(Exception):
    """Base application error with a safe, user-facing message."""

    message: str
    code: str = "APP_ERROR"
    details: Optional[dict[str, Any]] = None

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


class BadRequestError(AppError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code="BAD_REQUEST", details=details)


class NotFoundError(AppError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code="NOT_FOUND", details=details)


class ConflictError(AppError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code="CONFLICT", details=details)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Unauthorized", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code="UNAUTHORIZED", details=details)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Forbidden", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code="FORBIDDEN", details=details)


class ConfigurationError(AppError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code="CONFIG_ERROR", details=details)
