from __future__ import annotations

from turboprint_logger.exceptions.core.base import CoreException

__all__ = ("RecordException",)


class RecordException(CoreException):
    """Base exception for all record exceptions."""
