from __future__ import annotations

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.base import LibraryImportError
from turboprint_logger.interfaces import Filter
from turboprint_logger.translate import t
from turboprint_logger.utils.imports import try_import

__all__ = ("DeduplicationFilter",)

TTLCache = try_import("cachetools", "TTLCache")


class DeduplicationFilter(Filter):
    __slots__ = ("cache",)

    def __init__(self, maxsize: int = 1000, seconds: float = 1.0) -> None:
        if not TTLCache:
            msg = t("common.library_not_installed", library="cachetools")
            raise LibraryImportError(msg)
        self.cache = TTLCache(maxsize=maxsize, ttl=seconds)

    def filter(self, record: Record) -> bool:
        key = (record.logger_id, record.level.name, record.message)
        result = key not in self.cache
        if result:
            self.cache[key] = record
        return result
