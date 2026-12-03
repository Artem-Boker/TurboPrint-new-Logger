from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("HandlersManagerException",)


class HandlersManagerException(ManagerException):
    """Base exception for all handlers manager exceptions."""
