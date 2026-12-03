from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("LevelManagerException",)


class LevelManagerException(ManagerException):
    """Base exception for all level manager exceptions."""
