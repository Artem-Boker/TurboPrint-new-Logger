from __future__ import annotations

from turboprint_logger.exceptions.managers.base import ManagerException

__all__ = ("ProcessorsManagerException",)


class ProcessorsManagerException(ManagerException):
    """Base exception for all processors manager exceptions."""
