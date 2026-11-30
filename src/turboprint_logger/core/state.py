from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.exceptions.core import InvalidLevelError, InvalidLevelTypeError
from turboprint_logger.managers import MetricsManager
from turboprint_logger.managers.context import ContextManager
from turboprint_logger.managers.filters import FiltersManager
from turboprint_logger.managers.flags import FlagsManager
from turboprint_logger.managers.formatter import FormatterManager
from turboprint_logger.managers.handlers import HandlersManager
from turboprint_logger.managers.level import LevelManager
from turboprint_logger.managers.processors import ProcessorsManager
from turboprint_logger.managers.status import StatusManager
from turboprint_logger.managers.tags import TagsManager

if TYPE_CHECKING:
    from turboprint_logger.core.container import Container
    from turboprint_logger.core.logger import Logger

__all__ = ("LoggerState", "apply_config", "resolve_level")


def resolve_level(value: object) -> LevelType:
    """Normalize ``LevelType`` / ``str`` / ``int`` to a registered level."""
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


@dataclass(slots=True)
class LoggerState:
    """All mutable state of a single logger.

    Note:
        ``ContextManager`` и ``TagsManager`` — **личные** y логгера,
        ``handlers / filters / processors / level / formatter / metrics /
        status`` — могут разделяться между ``bind()``-клонами, как и в
        оригинальной реализации на ``copy(self)``.
    """

    name: str
    logger_id: int
    container: Container

    parent: Logger | None = None
    propagate: bool = True

    context: ContextManager = field(default_factory=ContextManager)
    tags: TagsManager = field(default_factory=TagsManager)
    flags: FlagsManager = field(default_factory=FlagsManager)
    filters: FiltersManager = field(default_factory=FiltersManager)
    handlers: HandlersManager = field(default_factory=HandlersManager)
    processors: ProcessorsManager = field(default_factory=ProcessorsManager)
    level: LevelManager = field(default_factory=LevelManager)
    formatter: FormatterManager = field(default_factory=FormatterManager)
    metrics: MetricsManager = field(default_factory=MetricsManager)
    status: StatusManager = field(default_factory=StatusManager)

    def __repr__(self) -> str:
        return (
            f"LoggerState(name={self.name!r}, id={self.logger_id}, "
            f"level={self.level.get()!r}, "
            f"logger_status={self.status.logger.get()!r})"
        )


def apply_config(state: LoggerState, config: Config) -> None:  # noqa: C901
    """Apply a :class:`Config` to a :class:`LoggerState` in place.

    ``None`` in ``Config`` means "do not touch" — используется фабрикой,
    когда ключ отсутствует в файле конфигурации.
    """
    if config.level is not None:
        state.level.set(resolve_level(config.level))

    if config.formatter is not None:
        state.formatter.set(config.formatter)

    if config.processors is not None:
        state.processors.clear()
        state.processors.add(*config.processors)

    if config.handlers is not None:
        state.handlers.clear()
        state.handlers.add(*config.handlers)

    if config.filters is not None:
        state.filters.clear()
        state.filters.add(*config.filters)

    if config.propagate is not None:
        state.propagate = config.propagate

    if config.context is not None:
        state.context.update(**config.context)

    if config.tags is not None:
        state.tags.clear()
        state.tags.add(*config.tags)

    if config.flags is not None:
        state.flags.clear()
        state.flags.update(**config.flags)

    # ``Config.status`` — мастер-переключатель логгера
    # (StatusManager.logger), a не весь StatusManager.
    if config.status is not None:
        state.status.logger.set(config.status)
