from __future__ import annotations

import sys
from sys import stdout as default_output
from threading import RLock
from typing import TextIO

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.handlers import CloseException, InvalidStreamError
from turboprint_logger.interfaces import Filter, Formatter, Handler
from turboprint_logger.utils.std import write_error

__all__ = ("StreamHandler",)


class StreamHandler(Handler):
    __slots__ = ("_closed", "_lock", "end", "stream")

    def __init__(
        self,
        stream: TextIO = default_output,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
        end: str = "\n",
    ) -> None:
        super().__init__(level, formatter, filters)
        if not callable(getattr(stream, "write", None)):
            msg = "stream must provide a callable 'write' method"
            raise InvalidStreamError(msg)
        self.end = end
        self.stream = stream
        self._closed = False
        self._lock = RLock()

    def emit(self, record: Record) -> None:
        with self._lock:
            formatter = self.formatter or record.logger.formatter.get()
            try:
                self.stream.write(formatter.format(record) + self.end)
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    f"{exc.__class__.__name__}[{self.__class__.__name__}]: Failed to write to stream: {exc}"  # ruff: ignore[line-too-long]
                )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            with self._lock:
                stream = self.stream
                if stream is not None and not getattr(stream, "closed", False):
                    stream.flush()
        except Exception as exc:
            if getattr(sys, "is_finalizing", lambda: False)():
                return
            msg = f"failed to close stream: {exc}"
            raise CloseException(msg) from exc
