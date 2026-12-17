from __future__ import annotations

from sys import stdout as default_output
from threading import RLock, Timer
from typing import TextIO

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.handlers import (
    CloseException,
    InvalidBufferSizeError,
    InvalidStreamError,
    InvalidStreamFlushIntervalError,
)
from turboprint_logger.interfaces import Filter, Formatter, Handler
from turboprint_logger.translate import t

__all__ = ("BufferedStreamHandler",)


class BufferedStreamHandler(Handler):
    # Публичный конструктор: позиционные параметры — часть заявленного API.
    __slots__ = (
        "_closed",
        "_lock",
        "_timer",
        "buffer",
        "buffer_size",
        "flush_interval",
        "stream",
    )

    def __init__(  # ruff: ignore[too-many-parameters, too-many-positional-parameters]
        self,
        stream: TextIO = default_output,
        buffer_size: int = 1_000,
        flush_interval: float = 60,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
    ) -> None:
        super().__init__(level, formatter, filters)
        if not callable(getattr(stream, "write", None)):
            msg = t("handlers.stream_missing_method", method="write")
            raise InvalidStreamError(msg)
        if not callable(getattr(stream, "flush", None)):
            msg = t("handlers.stream_missing_method", method="flush")
            raise InvalidStreamError(msg)
        if not isinstance(buffer_size, int):
            msg = t("handlers.buffer_size_not_integer")
            raise InvalidBufferSizeError(msg)
        if buffer_size < 1:
            msg = t("common.must_be_positive", name="buffer_size")
            raise InvalidBufferSizeError(msg)
        if not isinstance(flush_interval, int | float):
            msg = t("common.must_be_number", name="flush_interval")
            raise InvalidStreamFlushIntervalError(msg)
        if flush_interval <= 0:
            msg = t("common.must_be_positive", name="flush_interval")
            raise InvalidStreamFlushIntervalError(msg)
        self.stream = stream
        self.buffer: list[str] = []
        self.buffer_size = buffer_size
        self.flush_interval = flush_interval
        self._timer: Timer | None = None
        self._closed = False
        self._lock = RLock()
        self._schedule_flush()

    def _schedule_flush(self) -> None:
        with self._lock:
            if self._closed:
                return
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None
            timer = Timer(interval=self.flush_interval, function=self._on_timer_flush)
            timer.daemon = True
            self._timer = timer
            timer.start()

    def _on_timer_flush(self) -> None:
        try:
            self.flush()
        finally:
            with self._lock:
                if not self._closed:
                    self._schedule_flush()

    def emit(self, record: Record) -> None:
        with self._lock:
            formatter = self.formatter or record.logger.formatter.get()
            self.buffer.append(formatter.format(record))
            if len(self.buffer) >= self.buffer_size:
                self.flush()

    def flush(self) -> None:
        with self._lock:
            if self.buffer:
                data = "\n".join(self.buffer) + "\n"
                self.stream.write(data)
                self.stream.flush()
                self.buffer.clear()

    def close(self) -> None:
        with self._lock:
            self._closed = True
            try:
                if self._timer is not None:
                    self._timer.cancel()
                    if self._timer.is_alive():
                        self._timer.join(timeout=1.0)
            except Exception as exc:
                msg = t("handlers.stream_close_failed", exc=exc)
                raise CloseException(msg) from exc
            self._timer = None
            self.flush()
