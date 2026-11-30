from __future__ import annotations

from contextlib import suppress
from dataclasses import replace as dataclass_replace
from threading import Lock, RLock
from typing import TYPE_CHECKING, ClassVar

from turboprint_logger import formatters
from turboprint_logger.core.config import Config
from turboprint_logger.core.factory import LoggerFactory
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.exceptions.core import ContainerInstantiationError
from turboprint_logger.handlers.stream import StreamHandler
from turboprint_logger.managers.collections import DefaultManager, GlobalManager
from turboprint_logger.utils.normalizers import (
    normalize_container_name,
    normalize_logger_name,
)

if TYPE_CHECKING:
    from turboprint_logger.core.logger import Logger
    from turboprint_logger.core.state import LoggerState

__all__ = ("Container", "get_default_container")

_DEFAULT_CONTAINER_NAME = "default"


class Container:
    __slots__ = (
        "_container_lock",
        "_factory",
        "_loggers",
        "_name",
        "_prefix_configs",
        "_root_logger",
        "defaults",
        "globals",
    )

    _containers: ClassVar[dict[str, Container]] = {}
    _get_container_lock = Lock()

    def __init__(self) -> None:
        self._container_lock: RLock
        self._root_logger: Logger | None
        self._loggers: dict[str, Logger]
        self._factory: LoggerFactory
        self._name: str
        self._prefix_configs: dict[str, Config]
        self.globals: GlobalManager
        self.defaults: DefaultManager
        msg = "Container cannot be instantiated directly. Use Container.get_container()"
        raise ContainerInstantiationError(msg)

    @property
    def name(self) -> str:
        return self._name

    @classmethod
    def _create(cls, name: str = _DEFAULT_CONTAINER_NAME) -> Container:
        self = super().__new__(cls)
        self._container_lock = RLock()
        self._root_logger = None
        self._loggers = {}
        self._factory = LoggerFactory(self)
        self._name = name
        self._prefix_configs = {}
        self.globals = GlobalManager()
        self.defaults = DefaultManager()
        return self

    @classmethod
    def get_container(cls, name: str = _DEFAULT_CONTAINER_NAME) -> Container:
        name = normalize_container_name(name)
        with cls._get_container_lock:
            if name == _DEFAULT_CONTAINER_NAME:
                return _DEFAULT_CONTAINER
            if name not in cls._containers:
                container = Container._create(name)
                cls._containers[name] = container
                return container
            return cls._containers[name]

    def set_default_config_for(self, prefix: str, config: Config) -> None:
        key = normalize_logger_name(prefix)
        with self._container_lock:
            self._prefix_configs[key] = config

    def _resolve_config_for(self, name: str) -> Config | None:
        with self._container_lock:
            if not self._prefix_configs:
                return None
            best: Config | None = None
            best_len = -1
            for prefix, cfg in self._prefix_configs.items():
                if (name == prefix or name.startswith(prefix + ".")) and len(
                    prefix
                ) > best_len:
                    best = cfg
                    best_len = len(prefix)
            return best

    @staticmethod
    def _normalize_for_defaults(config: Config) -> Config:
        return dataclass_replace(
            config,
            processors=config.processors or None,
            handlers=config.handlers or None,
            filters=config.filters or None,
            context=config.context or None,
            tags=config.tags or None,
        )

    def _apply_defaults_for(self, state: LoggerState, config: Config) -> None:
        if config.handlers is None:
            handlers = self.defaults.handlers.get()
            state.handlers.add(*handlers)

        if config.filters is None:
            filters = self.defaults.filters.get()
            state.filters.add(*filters)

        if config.processors is None:
            processors = self.defaults.processors.get()
            state.processors.add(*processors)

        if config.level is None:
            level = self.defaults.level.get()
            state.level.set(level)

        if config.formatter is None:
            formatter = self.defaults.formatter.get()
            state.formatter.set(formatter)

        if config.context is None:
            context = self.defaults.context.get()
            state.context.update(**context)

        if config.tags is None:
            tags = self.defaults.tags.get()
            state.tags.add(*tags)

    def get_metrics(self) -> dict[str, dict[LevelType, int]]:
        with self._container_lock:
            loggers = []
            if self._root_logger:
                loggers.append(self._root_logger)
            loggers.extend(self._loggers.values())
            return {logger.name: logger.metrics.items() for logger in loggers}

    def flush(self) -> None:
        seen: set[int] = set()

        def _flush(manager) -> None:  # noqa: ANN001
            for handler in manager.get():
                if id(handler) in seen:
                    continue
                seen.add(id(handler))
                flush = getattr(handler, "flush", None)
                if flush is None:
                    continue
                with suppress(Exception):
                    flush()

        with self._container_lock:
            loggers = list(self._loggers.values())
            root = self._root_logger

        _flush(self.globals.handlers)
        _flush(self.defaults.handlers)
        for logger in loggers:
            _flush(logger.handlers)
        if root is not None:
            _flush(root.handlers)

    def configure(self, config: Config) -> None:
        with self._container_lock:
            loggers = list(self._loggers.values())
            root = self._root_logger

        for logger in loggers:
            logger.configure(config)
        if root is not None:
            root.configure(config)

    def __str__(self) -> str:
        return f"{self.__class__.__name__}({self.name})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"name={self.name}, "
            f"loggers={tuple(self._loggers.keys())}, "
            f"globals={self.globals!r}, "
            f"defaults={self.defaults!r})"
        )


_DEFAULT_CONTAINER = Container._create(_DEFAULT_CONTAINER_NAME)
_DEFAULT_CONTAINER.defaults.handlers.add(
    StreamHandler(formatter=formatters.SimpleFormatter(colored=True))
)
_DEFAULT_CONTAINER.defaults.level.set(Level.ERROR)


def get_default_container() -> Container:
    return _DEFAULT_CONTAINER
