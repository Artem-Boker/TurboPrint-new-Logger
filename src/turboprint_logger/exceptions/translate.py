from __future__ import annotations

from turboprint_logger.exceptions import TurboPrintException

__all__ = ("TranslateException", "TranslateKeyError", "TranslateLanguageError")


class TranslateException(TurboPrintException):
    """Base exception for all translate exceptions."""


class TranslateLanguageError(TranslateException):
    """Exception raised when a language is not supported."""


class TranslateKeyError(TranslateException):
    """Exception raised when a key is not found."""
