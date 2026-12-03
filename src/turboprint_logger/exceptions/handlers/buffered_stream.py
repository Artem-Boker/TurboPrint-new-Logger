from __future__ import annotations

from turboprint_logger.exceptions.handlers.stream import StreamHandlerException

__all__ = ("BufferedStreamHandlerException",)


class BufferedStreamHandlerException(StreamHandlerException):
    """Base exception for all buffered stream handler exceptions."""
