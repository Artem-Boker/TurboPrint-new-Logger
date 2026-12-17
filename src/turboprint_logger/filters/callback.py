from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter
from turboprint_logger.utils.std import write_error

__all__ = ("CallbackFilter",)

_ErrorMode = Literal["pass", "drop", "raise"]


class CallbackFilter(Filter):
    __slots__ = ("_fn", "_on_error")

    def __init__(
        self,
        fn: Callable[[Record], bool],
        *,
        on_error: _ErrorMode = "raise",
    ) -> None:
        self._fn = fn
        self._on_error = on_error

    def filter(self, record: Record) -> bool:
        try:
            result = self._fn(record)
        except Exception as exc:
            if self._on_error == "raise":
                raise
            write_error(
                "common.component_error",
                exc_name=type(exc).__name__,
                class_name=self.__class__.__name__,
                exc=exc,
            )
            return self._on_error == "pass"

        return bool(result)
