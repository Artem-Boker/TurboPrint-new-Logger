"""Тесты импортов и метаданных пакета."""

from __future__ import annotations

import turboprint_logger
from turboprint_logger import get_container, get_logger
from turboprint_logger.core.config import Config
from turboprint_logger.core.container import Container
from turboprint_logger.core.factory import LoggerFactory
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger import Logger
from turboprint_logger.core.pipeline import LoggerPipeline
from turboprint_logger.core.record import Record
from turboprint_logger.core.state import LoggerState
from turboprint_logger.exceptions.core import PluginAlreadyRegisteredError
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler
from turboprint_logger.integrations.logging import LoggingAdapter
from turboprint_logger.managers.config import ConfigManager
from turboprint_logger.managers.status import StatusManager


def test_version() -> None:
    assert turboprint_logger.__version__ == "0.4.1"


def test_public_api_imports() -> None:
    assert isinstance(Level.DEBUG, LevelType)
    assert callable(get_logger)
    assert callable(get_container)
    assert issubclass(Logger, object)
    assert issubclass(Record, object)
    assert issubclass(Config, object)
    assert issubclass(Container, object)
    assert issubclass(LoggerFactory, object)
    assert issubclass(LoggerPipeline, object)
    assert issubclass(LoggerState, object)
    assert issubclass(StatusManager, object)
    assert issubclass(ConfigManager, object)
    assert issubclass(SimpleFormatter, object)
    assert issubclass(StreamHandler, object)
    assert issubclass(LoggingAdapter, object)
    assert issubclass(PluginAlreadyRegisteredError, Exception)


def test_default_levels_registered() -> None:
    for name in (
        "NOTSET",
        "TRACE",
        "VERBOSE",
        "DEBUG",
        "LOG",
        "INFO",
        "NOTICE",
        "SUCCESS",
        "PERFORMANCE",
        "EVENT",
        "WARNING",
        "SECURITY",
        "ERROR",
        "AUDIT",
        "CRITICAL",
        "ALERT",
        "FATAL",
        "EMERGENCY",
    ):
        lvl = Level.get_by_name(name)
        assert lvl is not None, f"missing level {name}"
        assert Level.get_by_value(lvl.value) is lvl
        assert Level.get_by_value(lvl.value) is lvl
