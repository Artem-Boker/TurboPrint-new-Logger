from __future__ import annotations

from turboprint_logger.exceptions.filters.base import FilterException

__all__ = ("ContextFilterException",)


class ContextFilterException(FilterException):
    """Base exception for all context filter exceptions."""
