from __future__ import annotations

from contextlib import suppress
from typing import TYPE_CHECKING, Any

from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.pipeline import LoggerPipeline
from turboprint_logger.core.record import ExcInfo
from turboprint_logger.core.state import apply_config

if TYPE_CHECKING:
    from turboprint_logger.core.container import Container
    from turboprint_logger.core.factory import LoggerFactory
    from turboprint_logger.core.state import LoggerState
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

__all__ = ("Logger",)


class Logger:
    """Public logger facade.

    Держит :class:`LoggerState` (данные) и :class:`LoggerPipeline`
    (поведение).  Фабрика используется только для ``get_child`` / ``bind``.
    """

    __slots__ = ("_factory", "_pipeline", "_state")

    def __init__(self, state: LoggerState, factory: LoggerFactory) -> None:
        self._state = state
        self._factory = factory
        self._pipeline = LoggerPipeline(state, logger=self)

    # ------------------------------------------------------------------ #
    # Public level methods
    # ------------------------------------------------------------------ #
    def log(  # noqa: PLR0913
        self,
        level: LevelType,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
        exc_info: ExcInfo | None = None,
    ) -> None:
        self._pipeline.log(
            level,
            message,
            tags=tags,
            extra=extra,
            stacklevel=stacklevel + 1,
            exc_info=exc_info,
        )

    def _emit(
        self,
        level: LevelType,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        # +1 за собственный кадр _emit.
        self._pipeline.log(
            level,
            message,
            tags=tags,
            extra=extra,
            stacklevel=stacklevel + 1,
        )

    def trace(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.TRACE, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def verbose(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.VERBOSE, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def debug(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.DEBUG, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def info(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.INFO, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def notice(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.NOTICE, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def success(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.SUCCESS, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def warning(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.WARNING, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def error(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.ERROR, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def critical(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.CRITICAL, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def security(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.SECURITY, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    def audit(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 1,
    ) -> None:
        self._emit(
            Level.AUDIT, message, tags=tags, extra=extra, stacklevel=stacklevel + 1
        )

    # ------------------------------------------------------------------ #
    # Introspection
    # ------------------------------------------------------------------ #
    def is_enabled_for(self, level: LevelType) -> bool:
        state = self._state
        if not state.status.logger.get():
            return False
        return state.level.passed_level(level)

    # ------------------------------------------------------------------ #
    # Factory-level operations
    # ------------------------------------------------------------------ #
    @classmethod
    def get_logger(
        cls,
        name: str,
        config: Config | None = None,
        container: Container | None = None,
    ) -> Logger:
        from turboprint_logger.core.container import (  # noqa: PLC0415
            get_default_container,
        )

        container = container or get_default_container()
        return container._factory.get(name, config)

    def get_child(self, suffix: str) -> Logger:
        child_name = f"{self._state.name}.{suffix.strip('.')}"
        return self._factory.get(child_name)

    def bind(
        self, *, tags: tuple[str], flags: dict[str, bool], context: dict[str, Any]
    ) -> Logger:
        return self._factory.spawn_bound(self, tags, flags, context)

    def configure(self, config: Config) -> None:
        """Apply ``config`` and close handlers that were removed."""
        old_handlers = tuple(self._state.handlers.get())
        apply_config(self._state, config)
        new_handlers = self._state.handlers.get()
        for handler in old_handlers:
            if handler in new_handlers:
                continue
            with suppress(Exception):
                handler.close()

    def flush(self) -> None:
        for handler in self._state.handlers.get():
            flush = getattr(handler, "flush", None)
            if flush is None:
                continue
            with suppress(Exception):
                flush()

    # ------------------------------------------------------------------ #
    # Manager accessors
    # ------------------------------------------------------------------ #
    @property
    def name(self) -> str:
        return self._state.name

    @property
    def logger_id(self) -> int:
        return self._state.logger_id

    @property
    def parent(self) -> Logger | None:
        return self._state.parent

    @property
    def propagate(self) -> bool:
        return self._state.propagate

    @propagate.setter
    def propagate(self, value: bool) -> None:
        self._state.propagate = value

    @property
    def context(self) -> ContextManager:
        return self._state.context

    @property
    def tags(self) -> TagsManager:
        return self._state.tags

    @property
    def flags(self) -> FlagsManager:
        return self._state.flags

    @property
    def filters(self) -> FiltersManager:
        return self._state.filters

    @property
    def handlers(self) -> HandlersManager:
        return self._state.handlers

    @property
    def processors(self) -> ProcessorsManager:
        return self._state.processors

    @property
    def level(self) -> LevelManager:
        return self._state.level

    @property
    def formatter(self) -> FormatterManager:
        return self._state.formatter

    @property
    def metrics(self) -> MetricsManager:
        return self._state.metrics

    @property
    def status(self) -> StatusManager:
        return self._state.status

    # ------------------------------------------------------------------ #
    # Dunder
    # ------------------------------------------------------------------ #
    def __str__(self) -> str:
        return self._state.name

    def __repr__(self) -> str:
        return (
            f"Logger(name={self._state.name!r}, "
            f"id={self._state.logger_id}, "
            f"level={self._state.level.get()!r}, "
            f"status={self._state.status.logger.get()!r})"
        )
