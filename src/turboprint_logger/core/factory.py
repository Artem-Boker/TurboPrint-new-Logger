from __future__ import annotations

from itertools import count
from threading import RLock
from typing import TYPE_CHECKING

from turboprint_logger.core.config import Config
from turboprint_logger.core.logger import Logger
from turboprint_logger.core.state import LoggerState, apply_config
from turboprint_logger.managers.context import ContextManager
from turboprint_logger.managers.flags import FlagsManager
from turboprint_logger.managers.tags import TagsManager
from turboprint_logger.utils.normalizers import normalize_logger_name

if TYPE_CHECKING:
    from turboprint_logger.core.container import Container

__all__ = ("LoggerFactory",)

_ROOT_LOGGER_NAME = "root"


class LoggerFactory:
    """Owns the logger cache, id counter and creation lock.

    Использует ``RLock``: ``_create`` рекурсивно зовёт ``get()`` для родителя,
    и обычный ``Lock`` привёл бы к дедлоку.
    """

    __slots__ = ("_cache", "_container", "_ids", "_lock")

    def __init__(self, container: Container) -> None:
        self._container = container
        self._lock = RLock()
        self._ids = count()
        self._cache = container._loggers

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def get(
        self,
        name: str,
        config: Config | None = None,
    ) -> Logger:
        """Return the cached logger for ``name`` or create it (recursively)."""
        name = normalize_logger_name(name)
        with self._lock:
            existing = self._cache.get(name)
            if existing is not None:
                return existing
            logger = self._create(name, config)
            self._cache[name] = logger
            return logger

    def spawn_bound(
        self,
        parent: Logger,
        tags: tuple[str, ...],
        flags: dict[str, bool],
        context: dict[str, object],
    ) -> Logger:
        """Create a sibling of ``parent`` with merged tags/context.

        Результат **не кешируется**: он существует только как возвращаемое
        значение ``Logger.bind()`` и разделяет c родителем все менеджеры,
        кроме ``context`` и ``tags`` (как в старом ``copy(self)``).
        ``propagate=False`` — чтобы не дублировать запись в родительские
        обработчики.
        """
        parent_state = parent._state
        state = LoggerState(
            name=parent_state.name,
            logger_id=next(self._ids),
            container=parent_state.container,
            parent=parent_state.parent,
            propagate=False,
            context=ContextManager(
                **{**parent_state.context.get(), **context},
            ),
            tags=TagsManager(*{*parent_state.tags.get(), *tags}),
            flags=FlagsManager(**{**parent_state.flags.get(), **flags}),
            # Разделяемые менеджеры:
            filters=parent_state.filters,
            handlers=parent_state.handlers,
            processors=parent_state.processors,
            level=parent_state.level,
            formatter=parent_state.formatter,
            metrics=parent_state.metrics,
            status=parent_state.status,
        )
        return Logger(state, self)

    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #
    def _create(self, name: str, config: Config | None) -> Logger:
        # Явный конфиг → prefix-config → пустой.
        cfg = config or self._container._resolve_config_for(name) or Config()

        if name == _ROOT_LOGGER_NAME:
            parent: Logger | None = None
        else:
            parent_name = name.rsplit(".", 1)[0] if "." in name else _ROOT_LOGGER_NAME
            parent = self.get(parent_name)

        state = LoggerState(
            name=name,
            logger_id=next(self._ids),
            container=self._container,
            parent=parent,
        )

        normalized = self._container._normalize_for_defaults(cfg)
        self._container._apply_defaults_for(state, normalized)

        # Дочерние логгеры наследуют уровень родителя, если уровень
        # не задан явно в конфиге (container-defaults уже применены).
        if parent is not None and cfg.level is None:
            state.level.set(parent._state.level.get())

        apply_config(state, normalized)
        return Logger(state, self)
