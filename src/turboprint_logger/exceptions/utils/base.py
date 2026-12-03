from __future__ import annotations

from turboprint_logger.exceptions import TurboPrintException

__all__ = ("UtilsException",)


class UtilsException(TurboPrintException):
    """Base exception for all utils exceptions."""
