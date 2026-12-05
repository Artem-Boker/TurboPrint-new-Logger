from __future__ import annotations

from typing import Literal

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter
from turboprint_logger.utils.record import RECORD_FIELDS, get_string_record_field

__all__ = ("AttributeFilter",)


class AttributeFilter(Filter):
    __slots__ = ("key", "mode", "value")

    def __init__(
        self,
        value: str,
        key: RECORD_FIELDS | str = "message",
        mode: Literal["full", "startswith", "endswith", "in"] = "full",
    ) -> None:
        self.key = key
        self.value = value
        self.mode = mode

    def filter(self, record: Record) -> bool:
        return self._check(get_string_record_field(record, self.key), self.value)

    def _check(self, record_field: str, value: str) -> bool:
        match self.mode:
            case "full":
                return record_field == value
            case "startswith":
                return record_field.startswith(value)
            case "endswith":
                return record_field.endswith(value)
            case "in":
                return value in record_field
        return False
