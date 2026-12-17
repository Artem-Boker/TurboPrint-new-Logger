from __future__ import annotations

from contextlib import suppress
from dataclasses import replace as dataclass_replace
from threading import Lock, RLock
from typing import TYPE_CHECKING, ClassVar

from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.exceptions.core import ContainerInstantiationError
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers.stream import StreamHandler
from turboprint_logger.managers.collections import DefaultManager, GlobalManager
from turboprint_logger.translate import t
from turboprint_logger.utils.normalizers import (
    normalize_container_name,
    normalize_logger_name,
)

if TYPE_CHECKING:
    from turboprint_logger.core.logger import Logger
    from turboprint_logger.core.logger.types import LoggerManagersState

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
        self._name: str
        self._prefix_configs: dict[str, Config]
        self.globals: GlobalManager
        self.defaults: DefaultManager
        msg = t("core.container_direct_instantiation")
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

    def get_logger(self, name: str = "root", config: Config | None = None) -> Logger:
        from turboprint_logger.core.logger.base import Logger  # ruff: ignore[import-outside-top-level]

        name = normalize_logger_name(name)
        with self._container_lock:
            if name in self._loggers:
                return self._loggers[name]
            config = config or self._resolve_config_for(name) or Config()
            config = self._normalize_for_defaults(config)
            logger = Logger._create(name, config, self)
            self._loggers[name] = logger
            return logger

    def register_logger(self, logger: Logger) -> None:
        with self._container_lock:
            self._loggers[logger.name] = logger

    def unregister_logger(self, logger: Logger) -> None:
        with self._container_lock:
            self._loggers.pop(logger.name, None)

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
                if (name == prefix or name.startswith(f"{prefix}.")) and len(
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

    def _apply_defaults_for(self, state: LoggerManagersState, config: Config) -> None:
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
            loggers: list[Logger] = []
            if self._root_logger:
                loggers.append(self._root_logger)
            loggers.extend(self._loggers.values())
            return {logger.name: logger.metrics.items() for logger in loggers}

    def flush(self) -> None:
        seen: set[int] = set()

        def _flush(manager) -> None:  # ruff: ignore[unannotated-parameter]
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

    def shutdown(self) -> None:
        self.flush()
        with self._container_lock:
            loggers = list(self._loggers.values())
            root = self._root_logger
            self._loggers.clear()
            self._root_logger = None

        for logger in loggers:
            with suppress(Exception):
                logger.shutdown()
        if root is not None:
            with suppress(Exception):
                root.shutdown()

        self._close_managers_handlers(self.globals)
        self._close_managers_handlers(self.defaults)

    @staticmethod
    def _close_managers_handlers(manager) -> None:  # ruff: ignore[unannotated-parameter]
        for handler in tuple(manager.handlers.get()):
            with suppress(Exception):
                handler.close()

    def clone(self, name: str | None = None) -> Container:
        clone_name = normalize_container_name(name or f"{self._name}_clone")
        new_container = Container.get_container(clone_name)

        with self._container_lock:
            prefix_configs = dict(self._prefix_configs)
        for prefix, config in prefix_configs.items():
            new_container.set_default_config_for(prefix, config)

        self._copy_managers_state(self.globals, new_container.globals)
        self._copy_managers_state(self.defaults, new_container.defaults)
        return new_container

    @staticmethod
    def _copy_managers_state(src, dst) -> None:  # ruff: ignore[unannotated-parameter]
        dst.level.set(src.level.get())
        dst.formatter.set(src.formatter.get())
        dst.handlers.add(*src.handlers.get())
        dst.filters.add(*src.filters.get())
        dst.processors.add(*src.processors.get())
        dst.context.update(**src.context.get())
        dst.tags.add(*src.tags.get())
        for key, value in src.flags.get().items():
            dst.flags.update(**{key: value})
        dst.status.logger.set(src.status.logger.enabled)
        dst.status.handlers.set(src.status.handlers.enabled)
        dst.status.filters.set(src.status.filters.enabled)
        dst.status.global_handlers.set(src.status.global_handlers.enabled)
        dst.status.global_filters.set(src.status.global_filters.enabled)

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
    StreamHandler(formatter=SimpleFormatter(colored=True))
)
_DEFAULT_CONTAINER.defaults.formatter.set(SimpleFormatter(colored=False))
_DEFAULT_CONTAINER.defaults.level.set(Level.INFO)


def get_default_container() -> Container:
    return _DEFAULT_CONTAINER
