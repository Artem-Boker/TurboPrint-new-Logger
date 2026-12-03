from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING

from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger._typing import _LoggerBaseState
from turboprint_logger.core.logger.managers import LoggerManagersState
from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.core.levels import (
    InvalidLevelError,
    InvalidLevelTypeError,
)
from turboprint_logger.interfaces import Handler
from turboprint_logger.utils.std import write_error

if TYPE_CHECKING:
    from turboprint_logger.core.logger.base import Logger

__all__ = ("LoggerIntrospection", "apply_config")


def resolve_level(value: object) -> LevelType:
    if isinstance(value, LevelType):
        return value
    if isinstance(value, str):
        level = Level.get_by_name(value)
        if level is None:
            msg = f"Unknown level: {value!r}"
            raise InvalidLevelError(msg)
        return level
    if isinstance(value, int) and not isinstance(value, bool):
        level = Level.get_by_value(value)
        if level is None:
            msg = f"Unknown level value: {value!r}"
            raise InvalidLevelError(msg)
        return level
    msg = f"Invalid level value: {value!r} (expected LevelType, str or int)"
    raise InvalidLevelTypeError(msg)


def apply_config(  # noqa: C901
    logger_state: _LoggerBaseState, managers_state: LoggerManagersState, config: Config
) -> None:
    if config.level is not None:
        managers_state.level.set(resolve_level(config.level))

    if config.formatter is not None:
        managers_state.formatter.set(config.formatter)

    if config.processors is not None:
        managers_state.processors.clear()
        managers_state.processors.add(*config.processors)

    if config.handlers is not None:
        managers_state.handlers.clear()
        managers_state.handlers.add(*config.handlers)

    if config.filters is not None:
        managers_state.filters.clear()
        managers_state.filters.add(*config.filters)

    if config.propagate is not None:
        logger_state.propagate = config.propagate

    if config.context is not None:
        managers_state.context.update(**config.context)

    if config.tags is not None:
        managers_state.tags.clear()
        managers_state.tags.add(*config.tags)

    if config.flags is not None:
        managers_state.flags.clear()
        managers_state.flags.update(**config.flags)

    if config.status is not None:
        managers_state.status.logger.set(config.status)


class LoggerIntrospection:
    __slots__ = ("_managers_state",)

    def __init__(self, logger: Logger) -> None:
        self._managers_state = logger._managers_state

    def __str__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"status={self._managers_state.status.logger.enabled})"
        )

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(managers_state={self._managers_state!r})"

    def dispatch_chain(self, record: Record) -> None:
        if self._managers_state.status.handlers.get():
            self.dispatch_handlers(self._managers_state.handlers, record)

    @staticmethod
    def dispatch_handlers(
        handlers: Iterable[Handler],
        record: Record,
    ) -> None:
        for handler in handlers:
            try:
                handler.handle(record.copy())
            except Exception as exc:  # noqa: BLE001
                write_error(f"{type(exc).__name__}[{type(handler).__name__}]: {exc}\n")
