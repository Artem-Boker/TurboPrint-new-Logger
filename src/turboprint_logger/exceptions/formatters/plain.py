from __future__ import annotations

from turboprint_logger.exceptions.formatters.base import FormatterException

__all__ = ("PlainFormatterException",)


class PlainFormatterException(FormatterException):
    """Base exception for all plain formatter exceptions."""
