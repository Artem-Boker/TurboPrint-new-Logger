from __future__ import annotations

import logging
from bisect import bisect_right

from turboprint_logger.core.container import Container
from turboprint_logger.core.levels import Level, LevelType

__all__ = ("LoggingAdapter", "install_adapter", "logging_container")

_STD_TO_CUSTOM_LEVEL = {
    logging.NOTSET: Level.NOTSET,
    logging.DEBUG: Level.DEBUG,
    logging.INFO: Level.INFO,
    logging.WARN: Level.WARNING,
    logging.WARNING: Level.WARNING,
    logging.ERROR: Level.ERROR,
    logging.FATAL: Level.CRITICAL,
    logging.CRITICAL: Level.CRITICAL,
}
_SORTED_LEVELS = sorted(_STD_TO_CUSTOM_LEVEL)
logging_container = Container._create("logging")


class LoggingAdapter(logging.Handler):
    def __init__(self, level: int = logging.NOTSET) -> None:
        super().__init__(level)

    def emit(self, record: logging.LogRecord) -> None:
        logging_container.get_logger(record.name).metrics.add(
            self._get_level(record.levelno)
        )

    @staticmethod
    def _get_level(level: int) -> LevelType:
        index = bisect_right(_SORTED_LEVELS, level) - 1
        if index < 0:
            return Level.NOTSET
        return _STD_TO_CUSTOM_LEVEL[_SORTED_LEVELS[index]]


def install_adapter(level: int = logging.NOTSET) -> LoggingAdapter:
    handler = LoggingAdapter(level)
    logging.root.addHandler(handler)
    return handler
