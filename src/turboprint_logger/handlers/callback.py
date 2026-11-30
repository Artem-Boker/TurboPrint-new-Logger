# src/turboprint_logger/handlers/callback.py
from __future__ import annotations

from collections.abc import Callable

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter, Formatter, Handler

__all__ = ("CallbackHandler",)


class CallbackHandler(Handler):
    def __init__(
        self,
        callback: Callable[[Record], None],
        *,
        on_close: Callable[[], None] | None = None,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
    ) -> None:
        super().__init__(level, formatter, filters)
        self._callback = callback
        self._on_close = on_close

    def emit(self, record: Record) -> None:
        self._callback(record)

    def close(self) -> None:
        if self._on_close is not None:
            self._on_close()
