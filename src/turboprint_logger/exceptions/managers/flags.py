from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("FlagsManagerException",)


class FlagsManagerException(ManagerException):
    """Base exception for all flags manager exceptions."""
