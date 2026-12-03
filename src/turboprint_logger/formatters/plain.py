from __future__ import annotations

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter

__all__ = ("PlainFormatter",)


class PlainFormatter(Formatter):
    __slots__ = ()

    def format(self, record: Record) -> str:
        return record.message
