from __future__ import annotations

from collections.abc import Iterable

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter

__all__ = ("TagFilter",)


class TagFilter(Filter):
    __slots__ = ("check", "exclude", "include")

    def __init__(
        self,
        *,
        include: Iterable[str] | None = None,
        exclude: Iterable[str] | None = None,
    ) -> None:
        self.include: list[str] = list(include or [])
        self.exclude: list[str] = list(exclude or [])

    def filter(self, record: Record) -> bool:
        includes = all(tag in record.tags for tag in self.include)
        excludes = any(tag in record.tags for tag in self.exclude)
        return includes and not excludes
