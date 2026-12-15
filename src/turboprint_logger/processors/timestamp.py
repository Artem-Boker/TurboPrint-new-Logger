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
        format: Literal["iso", "epoch"] | Callable[[datetime], str] = "iso",  # ruff: ignore[builtin-parameter-shadowing]
    ) -> None:
        self.field = field
        self.format = format

    def start(self, record: Record) -> Record:
        if self.format == "iso":
            record.context[self.field] = record.date_time.isoformat()
        elif self.format == "epoch":
            record.context[self.field] = str(record.date_time.timestamp())
        elif isinstance(self.format, Callable):
            record.context[self.field] = self.format(record.date_time)
        return record
