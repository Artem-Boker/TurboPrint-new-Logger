from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Literal

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Processor

__all__ = ("TimestampProcessor",)


class TimestampProcessor(Processor):
    __slots__ = ("field", "format", "utc")

    def __init__(
        self,
        field: str = "timestamp",
        *,
        format: Literal["iso", "epoch"] | Callable[[datetime], str] = "iso",  # noqa: A002
        utc: bool = True,
    ) -> None:
        self.field = field
        self.format = format
        self.utc = utc

    def start(self, record: Record) -> Record:
        if self.format == "iso":
            record.timestamp = record.date_time.isoformat()
        elif self.format == "epoch":
            record.timestamp = str(record.date_time.timestamp())
        elif isinstance(self.format, Callable):
            record.timestamp = self.format(record.date_time)
        return record
