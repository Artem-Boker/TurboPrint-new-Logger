from __future__ import annotations

from turboprint_logger.exceptions.filters.base import FilterException

__all__ = ("CompositeFilterException",)


class CompositeFilterException(FilterException):
    """Base exception for all composite filter exceptions."""
