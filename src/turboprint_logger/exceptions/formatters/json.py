from __future__ import annotations

from turboprint_logger.exceptions.formatters.base import FormatterException

__all__ = ("JsonFormatterException",)


class JsonFormatterException(FormatterException):
    """Base exception for all json formatter exceptions."""
