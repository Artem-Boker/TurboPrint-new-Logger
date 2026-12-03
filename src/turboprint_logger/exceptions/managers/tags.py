from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("TagsManagerException",)


class TagsManagerException(ManagerException):
    """Base exception for all tags manager exceptions."""
