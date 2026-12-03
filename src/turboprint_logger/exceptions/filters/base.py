from __future__ import annotations

from turboprint_logger.exceptions import TurboPrintException

__all__ = (
    "FilterException",
    "InvalidFilterModeError",
    "InvalidRateLimitError",
    "NameFilterException",
    "RateLimitFilterException",
)


class FilterException(TurboPrintException):
    """Base exception for all filters exceptions."""


class NameFilterException(FilterException):
    """Base exception for all name filter exceptions."""


class InvalidFilterModeError(NameFilterException):
    """Raised when the filter mode is invalid."""


class RateLimitFilterException(FilterException):
    """Base exception for all rate limit filter exceptions."""


class InvalidRateLimitError(RateLimitFilterException):
    """Raised when the rate limit is invalid."""
