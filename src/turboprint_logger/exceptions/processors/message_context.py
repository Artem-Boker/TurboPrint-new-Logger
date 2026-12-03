from __future__ import annotations

from turboprint_logger.exceptions.processors.base import ProcessorException

__all__ = ("MessageContextProcessorException",)


class MessageContextProcessorException(ProcessorException):
    """Base exception for all message context processor exceptions."""
