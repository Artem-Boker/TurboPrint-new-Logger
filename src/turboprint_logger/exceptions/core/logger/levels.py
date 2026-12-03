from __future__ import annotations

from turboprint_logger.exceptions.core.logger.base import LoggerException

__all__ = ("LoggerLevelsException",)


class LoggerLevelsException(LoggerException):
    """Base exception for all logger level exceptions."""
