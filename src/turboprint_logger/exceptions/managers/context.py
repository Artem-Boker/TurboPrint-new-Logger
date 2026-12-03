from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("ContextManagerException",)


class ContextManagerException(ManagerException):
    """Base exception for all context manager exceptions."""
