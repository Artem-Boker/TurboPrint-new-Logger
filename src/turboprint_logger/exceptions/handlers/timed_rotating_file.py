from __future__ import annotations

from turboprint_logger.exceptions.handlers.rotating_file import (
    RotatingFileHandlerException,
)

__all__ = ("TimedRotatingFileHandlerException",)


class TimedRotatingFileHandlerException(RotatingFileHandlerException):
    """Base exception for all timed rotating file handler exceptions."""
