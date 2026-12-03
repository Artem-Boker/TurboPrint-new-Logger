from __future__ import annotations

from turboprint_logger.exceptions.formatters.base import FormatterException

__all__ = ("RegexFormatterException",)


class RegexFormatterException(FormatterException):
    """Base exception for all regex formatter exceptions."""
