from __future__ import annotations

from contextlib import suppress
from datetime import UTC
from datetime import datetime as dt
from datetime import timedelta as td
from gzip import open as gzip_open
from pathlib import Path
from shutil import copyfileobj
from time import time
from typing import Literal

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.handlers import (
    InvalidWhenValueRotatingFileHandlerError,
)
from turboprint_logger.handlers.file import FileHandler
from turboprint_logger.interfaces import Filter, Formatter
from turboprint_logger.translate import t

__all__ = ("TimedRotatingFileHandler",)


class TimedRotatingFileHandler(FileHandler):
    __slots__ = (
        "_rollover_at",
        "_rotation_seconds",
        "backup_count",
        "compress",
        "interval",
        "when",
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
        encoding: str = "utf-8",
        truncate_on_open: bool = False,
        compress: bool = True,
        when: Literal["S", "M", "H", "D", "MIDNIGHT", "W"] = "H",
        interval: int = 1,
        backup_count: int = 0,
    ) -> None:
        super().__init__(
            file_path=file_path,
            level=level,
            formatter=formatter,
            filters=filters,
            separator=separator,
            buffer_size=buffer_size,
            encoding=encoding,
            truncate_on_open=truncate_on_open,
        )
        self.compress = compress
        self.when = when.strip()
        self.interval = max(1, interval)
        self.backup_count = backup_count
        self._rotation_seconds = self._get_rotation_seconds()
        self._rollover_at = self._compute_rollover()

    def _get_rotation_seconds(self) -> int:
        multipliers = {
            "S": 1,
            "M": 60,
            "H": 60 * 60,
            "D": 60 * 60 * 24,
            "MIDNIGHT": 86400,
            "W": 60 * 60 * 24 * 7,
        }
        key = self.when.strip().upper()
        if key not in multipliers:
            msg = t("handlers.invalid_when", when=self.when)
            raise InvalidWhenValueRotatingFileHandlerError(msg)
        return multipliers[key]

    def _compute_rollover(self) -> float:
        if self.when.strip().upper() == "MIDNIGHT":
            now = dt.now(UTC)
            tomorrow = (now + td(days=1)).replace(
                hour=0,
                minute=0,
                second=0,
                microsecond=0,
            )
            return tomorrow.timestamp()
        return time() + self._get_rotation_seconds()

    def _should_rotate(self) -> bool:
        return time() >= self._rollover_at

    def _rotated_path(self, number: int) -> Path:
        path = Path(self.file_path)
        suffixes = path.suffixes
        stem = path.name.removesuffix("".join(suffixes)) if suffixes else path.name
        new_name = f"{stem}.{number}{''.join(suffixes)}"
        return path.parent / new_name

    @staticmethod
    def _compressed_path(path: Path) -> Path:
        return path.with_suffix(f"{path.suffix}.gz")

    def _rotate(self) -> None:
        with self._lock:
            if self.backup_count <= 0:
                with suppress(OSError):
                    Path(self.file_path).unlink(missing_ok=True)
                return

            for i in range(self.backup_count - 1, 0, -1):
                src = self._rotated_path(i)
                dst = self._rotated_path(i + 1)
                src_gz = self._compressed_path(src)
                dst_gz = self._compressed_path(dst)
                if src_gz.exists():
                    with suppress(OSError):
                        src_gz.replace(dst_gz)
                elif src.exists():
                    with suppress(OSError):
                        src.replace(dst)

            src = Path(self.file_path)
            dst = self._rotated_path(1)
            if src.exists():
                with suppress(OSError):
                    src.replace(dst)

            if self.compress and dst.exists():
                compressed_path = self._compressed_path(dst)
                try:
                    with (
                        dst.open("rb") as f_in,
                        gzip_open(compressed_path, "wb") as f_out,
                    ):
                        copyfileobj(f_in, f_out)
                    dst.unlink(missing_ok=True)
                except Exception:  # ruff: ignore[catch-exception-or-base-exception]
                    with suppress(OSError):
                        compressed_path.unlink(missing_ok=True)

    def _write(self, record: Record) -> None:
        with self._lock:
            if self._should_rotate():
                self.close()
                self._rotate()
                with self._lock:
                    self._open_file()
                    self._closed = False
                    self._schedule_flush()
                self._rollover_at = self._compute_rollover()

            super()._write(record)
