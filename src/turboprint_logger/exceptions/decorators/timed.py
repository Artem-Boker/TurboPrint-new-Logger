from __future__ import annotations

from turboprint_logger.exceptions.decorators.base import DecoratorException

__all__ = ("TimedDecoratorException",)


class TimedDecoratorException(DecoratorException):
    """Base exception for all timed decorator exceptions."""
