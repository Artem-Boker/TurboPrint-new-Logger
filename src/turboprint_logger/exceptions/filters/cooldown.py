from __future__ import annotations

from turboprint_logger.exceptions.filters.base import FilterException

__all__ = ("CooldownFilterException",)


class CooldownFilterException(FilterException):
    """Base exception for all cooldown filter exceptions."""
