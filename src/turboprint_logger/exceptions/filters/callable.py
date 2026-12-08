from __future__ import annotations

from turboprint_logger.exceptions.filters.base import FilterException

__all__ = ("CallbackFilterException",)


class CallbackFilterException(FilterException):
    """Base exception for all callable filter exceptions."""
