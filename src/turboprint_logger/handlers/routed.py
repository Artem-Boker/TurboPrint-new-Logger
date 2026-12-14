from __future__ import annotations

from collections.abc import Callable, Iterable

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter, Formatter, Handler

__all__ = ("RoutedHandler",)


class RoutedHandler(Handler):
    __slots__ = ("default", "routes")

    def __init__(
        self,
        routes: Iterable[tuple[Callable[[Record], bool], Handler]],
        *,
        default: Handler | None = None,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
    ) -> None:
        super().__init__(level, formatter, filters)
        self.routes = routes
        self.default = default

    def emit(self, record: Record) -> None:
        for predicate, handler in self.routes:
            if predicate(record):
                handler.handle(record)
                return
        if self.default:
            self.default.handle(record)

    def close(self) -> None:
        for handler in self.routes:
            handler[1].close()
        if self.default:
            self.default.close()
