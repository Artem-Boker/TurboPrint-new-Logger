from __future__ import annotations

from turboprint_logger.exceptions.utils.base import UtilsException

__all__ = ("StdUtilsException",)


class StdUtilsException(UtilsException):
    """Base exception for all std utils exceptions."""
