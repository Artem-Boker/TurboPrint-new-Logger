from __future__ import annotations

from turboprint_logger.exceptions.processors.base import ProcessorException

__all__ = ("FieldsProcessorException",)


class FieldsProcessorException(ProcessorException):
    """Base exception for all fields processor exceptions."""
