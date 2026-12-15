from __future__ import annotations

from typing import override

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter

__all__ = ("PlainFormatter",)


class PlainFormatter(Formatter):
    __slots__ = ()

    @override
    def format(self, record: Record) -> str:
        return record.message
