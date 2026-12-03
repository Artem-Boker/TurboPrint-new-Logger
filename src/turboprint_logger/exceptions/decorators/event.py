from __future__ import annotations

from turboprint_logger.exceptions.decorators.base import DecoratorException

__all__ = ("EventDecoratorException",)


class EventDecoratorException(DecoratorException):
    """Base exception for all event decorator exceptions."""
