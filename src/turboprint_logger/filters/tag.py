from __future__ import annotations

from collections.abc import Iterable

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter

__all__ = ("TagFilter",)


class TagFilter(Filter):
    __slots__ = ("check", "exclude", "include")

    def __init__(
        self, *, include: Iterable[str], exclude: Iterable[str], match_all: bool = True
    ) -> None:
        self.include = include
        self.exclude = exclude
        self.check = all if match_all else any

    def filter(self, record: Record) -> bool:
        includes = self.check(tag in record.tags for tag in self.include)
        excludes = self.check(tag in record.tags for tag in self.exclude)
        return includes and not excludes
