from __future__ import annotations

from turboprint_logger.exceptions.formatters.base import FormatterException

__all__ = ("SimpleFormatterException",)


class SimpleFormatterException(FormatterException):
    """Base exception for all simple formatter exceptions."""
