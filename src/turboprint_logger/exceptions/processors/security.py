from __future__ import annotations

from turboprint_logger.exceptions.processors.base import ProcessorException

__all__ = ("SecurityProcessorException",)


class SecurityProcessorException(ProcessorException):
    """Base exception for all security processor exceptions."""
