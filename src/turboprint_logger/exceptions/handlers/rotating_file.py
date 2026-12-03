from __future__ import annotations

from turboprint_logger.exceptions.handlers.base import HandlerException

__all__ = (
    "InvalidWhenValueRotatingFileHandlerError",
    "RotatingFileHandlerException",
)


class RotatingFileHandlerException(HandlerException):
    """Base exception for all rotating file handler exceptions."""


class InvalidWhenValueRotatingFileHandlerError(RotatingFileHandlerException):
    """Raised when the rotating file handler is invalid."""
