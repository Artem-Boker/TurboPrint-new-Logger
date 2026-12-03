from __future__ import annotations

from turboprint_logger.exceptions.filters.base import FilterException

__all__ = ("ExceptionFilterException",)


class ExceptionFilterException(FilterException):
    """Base exception for all exception filter exceptions."""
