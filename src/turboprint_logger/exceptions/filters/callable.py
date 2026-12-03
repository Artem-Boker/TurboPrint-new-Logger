from __future__ import annotations

from turboprint_logger.exceptions.filters.base import FilterException

__all__ = ("CallableFilterException",)


class CallableFilterException(FilterException):
    """Base exception for all callable filter exceptions."""
