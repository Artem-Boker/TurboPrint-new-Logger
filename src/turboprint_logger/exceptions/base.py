from __future__ import annotations

__all__ = ("LibraryImportError", "TurboPrintException")


class TurboPrintException(Exception):
    """Base exception for all turboprint exceptions"""


class LibraryImportError(TurboPrintException):
    """Exception raised when a library is not found"""
