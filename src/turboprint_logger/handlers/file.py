from __future__ import annotations

from pathlib import Path
from threading import RLock, Timer
from typing import IO

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.handlers import (
    CloseException,
    FileClosedError,
    FileOpenError,
    FileWriteError,
    InvalidFlushIntervalError,
    InvalidSeparatorError,
)
from turboprint_logger.interfaces import Filter, Formatter, Handler
from turboprint_logger.translate import t
from turboprint_logger.utils.std import write_error

__all__ = ("FileHandler",)


class FileHandler(Handler):
    __slots__ = (
        "_closed",
        "_file",
        "_lock",
        "_timer",
        "buffer_size",
        "encoding",
        "file_path",
        "flush_interval",
        "mode",
        "separator",
    )

    def __init__(  # ruff: ignore[too-many-parameters]
        self,
        file_path: str | Path,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
        *,
        separator: str = "\n",
        buffer_size: int | None = None,
        flush_interval: float = 60,
        encoding: str = "utf-8",
        truncate_on_open: bool = False,
    ) -> None:
        super().__init__(level, formatter, filters)
        if not isinstance(separator, str):
            msg = t("handlers.separator_not_string")
            raise InvalidSeparatorError(msg)
        if not isinstance(flush_interval, int | float):
            msg = t("common.must_be_number", name="flush_interval")
            raise InvalidFlushIntervalError(msg)
        if flush_interval <= 0:
            msg = t("common.must_be_positive", name="flush_interval")
            raise InvalidFlushIntervalError(msg)
        if not separator:
            msg = t("handlers.separator_empty")
            raise InvalidSeparatorError(msg)

        if buffer_size is None:
            self.buffer_size = -1
        elif buffer_size < 1:
            self.buffer_size = 1
        else:
            self.buffer_size = buffer_size

        self.file_path = Path(file_path)
        self.mode = "w" if truncate_on_open else "a"
        self.encoding = encoding
        self.separator = separator
        self.flush_interval = flush_interval
        self._timer: Timer | None = None
        self._closed = False
        self._file: IO | None = None
        self._lock = RLock()
        self._open_file()
        self._schedule_flush()

    def _schedule_flush(self) -> None:
        with self._lock:
            if self._closed:
                return
            if self._timer is not None:
                self._timer.cancel()
            timer = Timer(
                interval=self.flush_interval,
                function=lambda: (self.flush(), self._schedule_flush()),
            )
            timer.daemon = True
            self._timer = timer
            timer.start()

    def _open_file(self) -> None:
        with self._lock:
            try:
                self.file_path.parent.mkdir(parents=True, exist_ok=True)
                self.file_path.touch(exist_ok=True)
                self._file = self.file_path.open(
                    self.mode, encoding=self.encoding, buffering=self.buffer_size
                )
            except Exception as exc:
                msg = t("handlers.file_open_failed", path=self.file_path, exc=exc)
                raise FileOpenError(msg) from exc

    def flush(self) -> None:
        with self._lock:
            if self._closed:
                return
            if self._file and not self._file.closed:
                self._file.flush()

    def reopen(self) -> None:
        with self._lock:
            if self._file and not self._file.closed:
                self._file.close()
            self._file = None
            self._closed = False
            original_mode = self.mode
            self.mode = "a"
            try:
                self._open_file()
            finally:
                self.mode = original_mode
            self._schedule_flush()

    def close(self) -> None:
        with self._lock:
            self._closed = True
            try:
                if self._timer is not None:
                    self._timer.cancel()
                    self._timer = None
                if self._file and not self._file.closed:
                    self._file.close()
            except Exception as exc:
                msg = t("handlers.file_close_failed", path=self.file_path, exc=exc)
                raise CloseException(msg) from exc
            self._file = None

    def _write(self, record: Record) -> None:
        with self._lock:
            if self._file is None or self._file.closed:
                self._open_file()
            formatter = self.formatter or record.logger.formatter.get()
            if self._file and not self._file.closed:
                try:
                    self._file.write(formatter.format(record) + self.separator)
                except Exception as exc:
                    msg = t("handlers.file_write_failed", path=self.file_path, exc=exc)
                    raise FileWriteError(msg) from exc
            else:
                msg = t("handlers.file_closed", path=self.file_path)
                raise FileClosedError(msg)

    def emit(self, record: Record) -> None:
        try:
            self._write(record)
        except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
            write_error(
                "common.component_error",
                exc_name=exc.__class__.__name__,
                class_name=self.__class__.__name__,
                exc=exc,
            )
            try:
                self.reopen()
                self._write(record)
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    "handlers.file_reopen_failed",
                    exc_name=exc.__class__.__name__,
                    class_name=self.__class__.__name__,
                    path=self.file_path,
                    exc=exc,
                )
