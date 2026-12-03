from __future__ import annotations

from turboprint_logger.exceptions import TurboPrintException

__all__ = ("ItemNotFoundError", "ManagerException", "TemporaryMixinError")


class ManagerException(TurboPrintException):
    """Base exception for all managers exceptions."""


class ItemNotFoundError(ManagerException):
    """Raised when an item is not found in a manager."""


class TemporaryMixinError(ManagerException):
    """Raised when a temporary() call is used incorrectly."""
