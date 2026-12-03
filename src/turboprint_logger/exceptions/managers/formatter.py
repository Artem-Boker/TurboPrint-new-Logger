from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("FormatterManagerException",)


class FormatterManagerException(ManagerException):
    """Base exception for all formatter manager exceptions."""
