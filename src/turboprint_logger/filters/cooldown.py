from __future__ import annotations

from collections.abc import Callable
from contextvars import ContextVar

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter
from turboprint_logger.utils.record import RECORD_FIELDS, get_string_record_field

__all__ = ("CooldownFilter",)


class CooldownFilter(Filter):
    __slots__ = ("cooldown", "cooldown_keys", "field", "last_cooldown")

    def __init__(
        self,
        cooldown: float,
        *,
        key: RECORD_FIELDS | str | Callable[[Record], str] | None = None,
    ) -> None:
        self.cooldown = cooldown
        self.field = key
        self.cooldown_keys: ContextVar[dict[str, float]] = ContextVar(
            "cooldown_keys",
            default={},  # ruff: ignore[mutable-contextvar-default]
        )
        self.last_cooldown = 0.0

    def filter(self, record: Record) -> bool:
        key: str | None
        if self.field is None:
            key = None
            last_cooldown = self.last_cooldown
        else:
            if isinstance(self.field, Callable):
                key = self.field(record)
            else:
                key = get_string_record_field(record, self.field)

            if key in self.cooldown_keys.get():
                last_cooldown = self.cooldown_keys.get()[key]
            else:
                last_cooldown = 0.0

        if last_cooldown + self.cooldown > record.date_time.timestamp():
            return False

        if key and self.field:
            self.cooldown_keys.get()[key] = record.date_time.timestamp()
        self.last_cooldown = record.date_time.timestamp()
        return True
