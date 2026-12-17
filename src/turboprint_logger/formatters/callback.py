from __future__ import annotations

from collections.abc import Callable

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter
from turboprint_logger.utils.std import write_error

__all__ = ("CallbackFormatter",)


class CallbackFormatter(Formatter):
    __slots__ = ("_fn", "_on_error")

    def __init__(
        self,
        fn: Callable[[Record], str],
        *,
        on_error: Callable[[Record, BaseException], str] | None = None,
    ) -> None:
        self._fn = fn
        self._on_error = on_error

    def format(self, record: Record) -> str:
        try:
            result = self._fn(record)
        except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
            if self._on_error is not None:
                try:
                    return self._on_error(record, exc)
                except Exception as inner:  # ruff: ignore[catch-exception-or-base-exception]
                    write_error(
                        "formatters.on_error_failed",
                        exc_name=type(inner).__name__,
                        class_name=self.__class__.__name__,
                        exc=inner,
                    )
            write_error(
                "common.component_error",
                exc_name=type(exc).__name__,
                class_name=self.__class__.__name__,
                exc=exc,
            )
            return f"<formatter_error: {type(exc).__name__}: {exc}>"
        return result
