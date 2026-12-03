from __future__ import annotations

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter, Formatter, Handler

__all__ = ("NullHandler",)


class NullHandler(Handler):
    __slots__ = ()

    def __init__(
        self,
        *,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
    ) -> None:
        super().__init__(level, formatter, filters)

    def emit(self, record: Record) -> None:  # noqa: ARG002
        return None

    def close(self) -> None:
        return None
