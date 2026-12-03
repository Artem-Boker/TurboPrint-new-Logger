from __future__ import annotations

from collections.abc import Iterable

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter
from turboprint_logger.utils.normalizers import normalize_flag_key

__all__ = ("FlagFilter",)


class FlagFilter(Filter):
    def __init__(
        self,
        *,
        enabled: Iterable[str] | None = None,
        disabled: Iterable[str] | None = None,
        match_all: bool = True,
    ) -> None:
        self.enabled = frozenset(normalize_flag_key(flag) for flag in (enabled or ()))
        self.disabled = frozenset(normalize_flag_key(flag) for flag in (disabled or ()))
        self.check = all if match_all else any

    def filter(self, record: Record) -> bool:
        flags = record.flags
        enabled = not self.enabled or self.check(
            flags.get(name, False) for name in self.enabled
        )
        disabled = not self.disabled or self.check(
            not flags.get(name, False) for name in self.disabled
        )
        return enabled and disabled
