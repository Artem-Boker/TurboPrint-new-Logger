from __future__ import annotations

from random import random

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.handlers import SamplingRateError
from turboprint_logger.interfaces import Filter

__all__ = ("SamplingFilter",)


class SamplingFilter(Filter):
    __slots__ = ("rate",)

    def __init__(self, rate: float) -> None:
        if not 0 <= rate <= 1:
            msg = f"Invalid sampling rate: {rate}"
            raise SamplingRateError(msg)
        self.rate = rate

    def filter(self, record: Record) -> bool:  # noqa: ARG002
        return random() < self.rate  # noqa: S311
