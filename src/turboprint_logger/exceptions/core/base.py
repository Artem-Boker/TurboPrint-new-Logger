from __future__ import annotations

from turboprint_logger.exceptions import TurboPrintException

__all__ = ("CoreException",)


class CoreException(TurboPrintException):
    """Base exception for all core exceptions."""
