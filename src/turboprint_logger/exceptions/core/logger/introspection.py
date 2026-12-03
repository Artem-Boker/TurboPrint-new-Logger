from __future__ import annotations

from turboprint_logger.exceptions.core.logger.base import LoggerException

__all__ = ("IntrospectionException",)


class IntrospectionException(LoggerException):
    """Base exception for all introspection exceptions."""
