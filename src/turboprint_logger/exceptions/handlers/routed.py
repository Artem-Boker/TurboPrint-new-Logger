from __future__ import annotations

from turboprint_logger.exceptions.handlers.base import HandlerException

__all__ = ("RoutedHandlerException",)


class RoutedHandlerException(HandlerException):
    """Base exception for all routed handler exceptions."""
