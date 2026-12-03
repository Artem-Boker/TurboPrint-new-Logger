from __future__ import annotations

from turboprint_logger.exceptions import TurboPrintException

__all__ = (
    "CloseException",
    "HandlerException",
    "QueueHandlerClosedError",
    "QueueHandlerException",
    "SamplingHandlerException",
    "SamplingRateError",
)


class HandlerException(TurboPrintException):
    """Base exception for all handlers exceptions."""


class CloseException(HandlerException):
    """Raised when the handler cannot be closed."""


class QueueHandlerException(HandlerException):
    """Base exception for queue handler errors."""


class QueueHandlerClosedError(QueueHandlerException):
    """Raised when attempting to use a closed queue handler."""


class SamplingHandlerException(HandlerException):
    """Base exception for sampling handler errors."""


class SamplingRateError(SamplingHandlerException):
    """Raised when rate value out of range."""
