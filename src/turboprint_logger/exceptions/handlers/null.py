from __future__ import annotations

from turboprint_logger.exceptions.handlers.base import HandlerException

__all__ = ("NullHandlerException",)


class NullHandlerException(HandlerException):
    """Base exception for all null handler exceptions."""
