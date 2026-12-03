from __future__ import annotations

from turboprint_logger.exceptions.utils.base import UtilsException

__all__ = ("ReservedUtilsException",)


class ReservedUtilsException(UtilsException):
    """Base exception for all reserved utils exceptions."""
