from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("CollectionsException",)


class CollectionsException(ManagerException):
    """Base exception for all collections manager exceptions."""
