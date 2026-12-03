from __future__ import annotations

from collections.abc import Callable
from contextvars import ContextVar
from typing import Literal

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter

__all__ = ("CooldownFilter",)

_KEYS = Literal["message", "level_name", "logger_name", "file", "function", "line"]


class CooldownFilter(Filter):
    __slots__ = ("cooldown", "cooldowns_keys", "field", "last_cooldown")

    def __init__(
        self, cooldown: float, *, key: _KEYS | Callable[[Record], str] | None = None
    ) -> None:
        self.cooldown = cooldown
        self.field = key
        self.cooldowns_keys: ContextVar[dict[str, float]] = ContextVar(
            "cooldowns_keys",
            default={},  # noqa: B039
        )
        self.last_cooldown = 0.0

    def _get_field_value(self, key: _KEYS, record: Record) -> str:  # noqa: PLR0911
        match key.lower():
            case "message":
                return record.message
            case "level_name":
                return record.level.name
            case "logger_name":
                return record.logger.name
            case "file":
                return record.file
            case "function":
                return record.function
            case "line":
                return str(record.line)
            case _:
                return str(record.context.get(key.lower(), ""))

    def filter(self, record: Record) -> bool:
        if self.field is None:
            key = None
            last_cooldown = self.last_cooldown
        else:
            if isinstance(self.field, Callable):
                key = self.field(record)
            else:
                key = self._get_field_value(self.field, record)  # pyright: ignore[reportArgumentType]
            if key in self.cooldowns_keys.get():
                last_cooldown = self.cooldowns_keys.get()[key]
            else:
                last_cooldown = 0.0

        if last_cooldown + self.cooldown > record.date_time.timestamp():
            return False

        if key and self.field:
            self.cooldowns_keys.get()[key] = record.date_time.timestamp()
        self.last_cooldown = record.date_time.timestamp()
        return True
