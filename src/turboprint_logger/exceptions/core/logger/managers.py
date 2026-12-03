from __future__ import annotations

from turboprint_logger.exceptions.core.logger.base import LoggerException

__all__ = ("LoggerManagersException",)


class LoggerManagersException(LoggerException):
    """Base exception for all logger manager exceptions."""
