from __future__ import annotations

from collections.abc import Callable

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Processor

__all__ = ("CallbackProcessor",)


class CallbackProcessor(Processor):
    __slots__ = ("_on_end", "_on_start")

    def __init__(
        self,
        *,
        on_start: Callable[[Record], Record | None] | None = None,
        on_end: Callable[[Record], Record | None] | None = None,
    ) -> None:
        self._on_start = on_start
        self._on_end = on_end

    def start(self, record: Record) -> Record | None:
        if self._on_start:
            return self._on_start(record)
        return record

    def end(self, record: Record) -> Record | None:
        if self._on_end:
            return self._on_end(record)
        return record
