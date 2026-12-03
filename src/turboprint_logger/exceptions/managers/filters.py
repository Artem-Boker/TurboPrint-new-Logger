from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("FiltersManagerException",)


class FiltersManagerException(ManagerException):
    """Base exception for all filters manager exceptions."""
