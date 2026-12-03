from __future__ import annotations

from turboprint_logger.exceptions.processors.base import ProcessorException

__all__ = ("CallbackProcessorException",)


class CallbackProcessorException(ProcessorException):
    """Base exception for all callback processor exceptions."""
