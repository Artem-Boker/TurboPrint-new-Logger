from __future__ import annotations

import bisect
import logging
from typing import Any
from weakref import WeakSet

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger import Logger

__all__ = ("LoggingAdapter", "install_adapter")

# Соответствие стандартных уровней logging -> уровни turboprint.
_STD_TO_CUSTOM_LEVEL: dict[int, LevelType] = {
    logging.NOTSET: Level.NOTSET,
    logging.DEBUG: Level.DEBUG,
    logging.INFO: Level.INFO,
    logging.WARN: Level.WARNING,
    logging.WARNING: Level.WARNING,
    logging.ERROR: Level.ERROR,
    logging.FATAL: Level.CRITICAL,
    logging.CRITICAL: Level.CRITICAL,
}

# Отсортированные значения для поиска «ближайшего нижнего» уровня.
_STD_LEVELS_SORTED: list[int] = sorted(_STD_TO_CUSTOM_LEVEL)

# Служебные атрибуты LogRecord, которые не надо тащить в extra.
_STANDARD_RECORD_ATTRS: frozenset[str] = frozenset(
    {
        "args",
        "asctime",
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "module",
        "msecs",
        "message",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "taskName",
        "thread",
        "threadName",
    }
)

# Ключи из record, которые передаются в tp-логгер как именованные аргументы.
_KWARG_KEYS = ("tags", "context", "extra")

_INSTALLED: WeakSet[LoggingAdapter] = WeakSet()


class LoggingAdapter(logging.Handler):
    """Мост stdlib logging -> turboprint_logger."""

    def __init__(self, level: int = logging.NOTSET) -> None:
        super().__init__(level)

    # ---------------------------------------------------------------- emit
    def emit(self, record: logging.LogRecord) -> None:
        try:
            target = self._make_target(record)
            level = self._convert_level(record.levelno)
            message = record.getMessage()
            kwargs = self._extract_kwargs(record)
            target.log(level, message, **kwargs)
        except Exception:  # noqa: BLE001
            self.handleError(record)

    # ------------------------------------------------------------ helpers
    def _make_target(self, record: logging.LogRecord) -> Logger:
        """
        Возвращает tp-логгер c конфигурацией, привязанной к имени
        исходного stdlib-логгера. Конфигурация (уровни, хэндлеры, теги
        по умолчанию и т.п.) подтягивается Logger.get_logger по имени.
        """
        return Logger.get_logger(record.name)

    def _convert_level(self, levelno: int) -> LevelType:
        """
        Маппинг уровня stdlib -> tp.

        1. Точное совпадение в словаре.
        2. Точное совпадение c кастомным tp-уровнем.
        3. Иначе — ближайший меньший stdlib-уровень из словаря
           (чтобы записи не терялись, например GOOD(32) -> WARNING(30)).
        """
        if levelno in _STD_TO_CUSTOM_LEVEL:
            return _STD_TO_CUSTOM_LEVEL[levelno]

        custom = Level.get_by_value(levelno)
        if custom is not None:
            return custom

        idx = bisect.bisect_right(_STD_LEVELS_SORTED, levelno) - 1
        if idx >= 0:
            return _STD_TO_CUSTOM_LEVEL[_STD_LEVELS_SORTED[idx]]

        return Level.NOTSET

    def _extract_kwargs(self, record: logging.LogRecord) -> dict[str, Any]:
        """Собирает kwargs для tp-логгера из записи stdlib."""
        raw = {
            key: value
            for key, value in record.__dict__.items()
            if key not in _STANDARD_RECORD_ATTRS and not key.startswith("_")
        }

        kwargs: dict[str, Any] = {}

        # Информация o6 исключении.
        if record.exc_info is not None:
            kwargs["exc_info"] = record.exc_info

        # Явные поля tp-логгера: теги, контекст, произвольный extra.
        for key in _KWARG_KEYS:
            if key in raw:
                kwargs[key] = raw.pop(key)

        # Всё остальное — как обычные extra-поля.
        kwargs["extra"] = {**raw, **kwargs.pop("extra", {})}
        return kwargs


def install_adapter(level: int = logging.NOTSET) -> LoggingAdapter:
    """Устанавливает адаптер на корневой stdlib-логгер (идемпотентно)."""
    for installed in _INSTALLED:
        if installed.level == level:
            return installed

    handler = LoggingAdapter(level)
    logging.root.addHandler(handler)
    _INSTALLED.add(handler)
    return handler
