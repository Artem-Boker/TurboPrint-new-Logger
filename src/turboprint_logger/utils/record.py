from __future__ import annotations

from typing import Literal

from turboprint_logger.core.record import Record

__all__ = ("RECORD_FIELDS", "get_string_record_field")

type RECORD_FIELDS = Literal["message", "logger", "level", "file", "function"]


def get_string_record_field(record: Record, key: RECORD_FIELDS | str) -> str:
    match key.strip().lower():
        case "message":
            return record.message
        case "logger":
            return record.logger.name
        case "level":
            return record.level.name
        case "file":
            return record.file
        case "function":
            return record.function
        case _:
            return str(record.context.get(key.strip().lower(), ""))
