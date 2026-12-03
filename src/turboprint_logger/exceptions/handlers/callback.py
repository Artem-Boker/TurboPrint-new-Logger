from __future__ import annotations

from turboprint_logger.exceptions.handlers.base import HandlerException

__all__ = ("CallbackHandlerException",)


class CallbackHandlerException(HandlerException):
    """Base exception for all callback handler exceptions."""
