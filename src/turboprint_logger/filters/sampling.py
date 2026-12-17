from __future__ import annotations

from random import random

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.handlers import SamplingRateError
from turboprint_logger.interfaces import Filter
from turboprint_logger.translate import t

__all__ = ("SamplingFilter",)


class SamplingFilter(Filter):
    __slots__ = ("rate",)

    def __init__(self, rate: float) -> None:
        if not 0 <= rate <= 1:
            msg = t("filters.invalid_sampling_rate", rate=rate)
            raise SamplingRateError(msg)
        self.rate = rate

    def filter(self, record: Record) -> bool:  # ruff: ignore[unused-method-parameter]
        return random() < self.rate  # ruff: ignore[suspicious-non-cryptographic-random-usage]
