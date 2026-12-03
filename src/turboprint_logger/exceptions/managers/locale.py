from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("LocaleManagerException",)


class LocaleManagerException(ManagerException):
    """Base exception for all locale manager exceptions."""
