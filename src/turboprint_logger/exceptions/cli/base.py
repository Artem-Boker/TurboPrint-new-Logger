from __future__ import annotations

from turboprint_logger.exceptions import TurboPrintException

__all__ = ("CliException",)


class CliException(TurboPrintException):
    """Base exception for all cli exceptions."""
