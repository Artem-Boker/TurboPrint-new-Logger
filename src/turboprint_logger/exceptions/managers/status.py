from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("StatusManagerException",)


class StatusManagerException(ManagerException):
    """Base exception for all status manager exceptions."""
