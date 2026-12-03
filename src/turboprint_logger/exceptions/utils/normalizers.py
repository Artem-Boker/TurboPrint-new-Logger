from __future__ import annotations

from turboprint_logger.exceptions.utils.base import UtilsException

__all__ = (
    "InvalidContainerNameError",
    "InvalidContextKeyError",
    "InvalidFlagKeyError",
    "InvalidLevelNameError",
    "InvalidLoggerNameError",
    "NormalizerException",
)


class NormalizerException(UtilsException):
    """Base exception for all normalizers utils exceptions."""


class InvalidContainerNameError(NormalizerException):
    """Raised when the container name is invalid."""


class InvalidContextKeyError(NormalizerException):
    """Raised when the context key is invalid."""


class InvalidFlagKeyError(NormalizerException):
    """Raised when the flag key is invalid."""


class InvalidLevelNameError(NormalizerException):
    """Raised when the level name is invalid."""


class InvalidLoggerNameError(NormalizerException):
    """Raised when the logger name is invalid."""
