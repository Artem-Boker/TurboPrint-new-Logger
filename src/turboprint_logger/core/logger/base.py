from __future__ import annotations

from itertools import count
from threading import RLock

from turboprint_logger.core.config import Config
from turboprint_logger.core.container import (
    Container,
    get_default_container,
)
from turboprint_logger.core.logger._typing import _LoggerBaseState, _LoggerState
from turboprint_logger.core.logger.introspection import (
    LoggerIntrospection,
    apply_config,
)
from turboprint_logger.core.logger.levels import LoggerLevelMixin
from turboprint_logger.core.logger.lifecycle import LoggerLifecycleMixin
from turboprint_logger.core.logger.managers import (
    LoggerManagerAccessorsMixin,
    LoggerManagersState,
)
from turboprint_logger.core.logger.processing import LoggerProcessing
from turboprint_logger.exceptions.core.logger.base import LoggerInstantiationError
from turboprint_logger.utils.normalizers import normalize_logger_name

__all__ = ("Logger",)
_ROOT_LOGGER_NAME = "root"


class LoggerAccessorsMixin(_LoggerState):
    __slots__ = ()

    @property
    def name(self) -> str:
        return self._logger_state.name

    @property
    def logger_id(self) -> int:
        return self._logger_state.logger_id

    @property
    def parent(self) -> Logger:
        return self._logger_state.parent

    @property
    def container(self) -> Container:
        return self._logger_state.container

    @property
    def propagate(self) -> bool:
        return self._logger_state.propagate

    @propagate.setter
    def propagate(self, value: bool) -> None:
        self._logger_state.propagate = value


class Logger(
    LoggerManagerAccessorsMixin,
    LoggerLevelMixin,
    LoggerAccessorsMixin,
    LoggerLifecycleMixin,
):
    __slots__ = (
        "_container",
        "_introspection",
        "_lock",
        "_logger",
        "_logger_state",
        "_managers_state",
        "_processing",
    )
    _ids = count()

    def __init___(self) -> None:
        self._container: Container
        self._lock: RLock
        self._logger: Logger
        self._logger_state: _LoggerBaseState
        self._managers_state: LoggerManagersState
        self._processing: LoggerProcessing
        self._introspection: LoggerIntrospection
        msg = "Logger is a singleton class, use Logger.get_logger() instead"
        raise LoggerInstantiationError(msg)

    @classmethod
    def get_logger(
        cls,
        name: str = _ROOT_LOGGER_NAME,
        config: Config | None = None,
        container: Container | None = None,
    ) -> Logger:
        container = container or get_default_container()
        name = normalize_logger_name(name)
        existing = container._loggers.get(name)
        if existing is not None:
            return existing
        logger = Logger._create(name, config, container)
        container._loggers[name] = logger
        return logger

    @classmethod
    def _create(cls, name: str, config: Config | None, container: Container) -> Logger:
        self = super().__new__(cls)
        self._container = container
        self._lock = RLock()
        cfg = config or self._container._resolve_config_for(name) or Config()

        if name == _ROOT_LOGGER_NAME:
            parent = self
        else:
            parent_name = name.rsplit(".", 1)[0] if "." in name else _ROOT_LOGGER_NAME
            parent = self.get_logger(parent_name)

        self._logger = self
        self._logger_state = _LoggerBaseState(
            name=name,
            logger_id=next(self._ids),
            container=self._container,
            parent=parent,
        )
        self._managers_state = LoggerManagersState()
        self._processing = LoggerProcessing(self)
        self._introspection = LoggerIntrospection(self)

        normalized = self._container._normalize_for_defaults(cfg)
        self._container._apply_defaults_for(self._managers_state, normalized)

        if parent.name != self.name and cfg.level is None:
            self._managers_state.level.set(parent._managers_state.level.get())

        apply_config(self._logger_state, self._managers_state, normalized)
        return self

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f"Logger({self.name})"

    def clone(self, name: str | None = None) -> Logger:
        clone_name = normalize_logger_name(name or f"{self.name}.clone")
        config = Config(
            level=self._managers_state.level.get(),
            formatter=self._managers_state.formatter.get(),
            handlers=list(self._managers_state.handlers.get()),
            filters=list(self._managers_state.filters.get()),
            processors=list(self._managers_state.processors.get()),
            context=self._managers_state.context.get(),
            tags=set(self._managers_state.tags.get()),
            flags=self._managers_state.flags.get(),
            propagate=self._logger_state.propagate,
            status=self._managers_state.status.logger.enabled,
        )
        return Logger.get_logger(clone_name, config=config, container=self._container)
