from __future__ import annotations

from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger.managers import LoggerManagersState
from turboprint_logger.core.logger.types import LoggerBaseState
from turboprint_logger.exceptions.core.levels import (
    InvalidLevelError,
    InvalidLevelTypeError,
)
from turboprint_logger.translate import t

__all__ = ("apply_config",)


def resolve_level(value: object) -> LevelType:
    if isinstance(value, LevelType):
        return value
    if isinstance(value, str):
        level = Level.get_by_name(value)
        if level is None:
            msg = t("levels.unknown", value=repr(value))
            raise InvalidLevelError(msg)
        return level
    if isinstance(value, int) and not isinstance(value, bool):
        level = Level.get_by_value(value)
        if level is None:
            msg = t("levels.unknown_value", value=repr(value))
            raise InvalidLevelError(msg)
        return level
    msg = t("levels.invalid_value", value=repr(value))
    raise InvalidLevelTypeError(msg)


def apply_config(  # ruff: ignore[complex-structure]
    logger_state: LoggerBaseState, managers_state: LoggerManagersState, config: Config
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
