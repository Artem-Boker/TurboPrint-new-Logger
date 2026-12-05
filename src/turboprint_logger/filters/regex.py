from __future__ import annotations

from re import IGNORECASE, Pattern
from re import compile as re_compile

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter
from turboprint_logger.utils.record import RECORD_FIELDS, get_string_record_field

__all__ = ("RegexFilter",)


class RegexFilter(Filter):
    __slots__ = ("ignorecase", "key", "regex")

    def __init__(
        self,
        pattern: str | Pattern,
        key: RECORD_FIELDS | str = "message",
        *,
        ignorecase: bool = True,
    ) -> None:
        if isinstance(pattern, Pattern):
            self.regex = pattern
        else:
            flags = IGNORECASE if ignorecase else 0
            self.regex = re_compile(f"^{pattern}$", flags)
        self.key = key
        self.ignorecase = ignorecase

    def filter(self, record: Record) -> bool:
        text = get_string_record_field(record, self.key)
        return bool(self.regex.search(text))
