from __future__ import annotations

from turboprint_logger.exceptions.integrations.base import IntegrationException

__all__ = ("LoggingIntegrationException",)


class LoggingIntegrationException(IntegrationException):
    """Base exception for all logging integration exceptions."""
