from __future__ import annotations

from turboprint_logger.exceptions.core.base import CoreException

__all__ = ("RecordException", "RecordMutationError")


class RecordException(CoreException):
    """Base exception for all record exceptions."""


class RecordMutationError(RecordException):
    """Raised when a record is mutated."""
