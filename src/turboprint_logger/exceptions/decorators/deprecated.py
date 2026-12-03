from __future__ import annotations

from turboprint_logger.exceptions.decorators.base import DecoratorException

__all__ = ("DeprecatedDecoratorException",)


class DeprecatedDecoratorException(DecoratorException):
    """Base exception for all deprecated decorator exceptions."""
