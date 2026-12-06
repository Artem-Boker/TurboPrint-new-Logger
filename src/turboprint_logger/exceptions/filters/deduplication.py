from __future__ import annotations

from turboprint_logger.exceptions.filters.base import FilterException

__all__ = ("DeduplicationFilterException",)


class DeduplicationFilterException(FilterException):
    """Base exception for all deduplication filter exceptions."""
