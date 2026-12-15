from __future__ import annotations

from contextlib import suppress as __suppress

from . import decorators, filters, formatters, handlers, processors
from .core import (
    Config,
    Container,
    Level,
    LevelType,
    Logger,
    Record,
    get_default_container,
)
from .core import plugins as __plugins
from .exceptions.core import PluginAlreadyRegisteredError as __PARE
from .integrations.logging import LoggingAdapter, install_adapter
from .managers import ConfigManager, LocaleManager

get_logger = Logger.get_logger  # ruff: ignore[non-empty-init-module]
get_container = Container.get_container  # ruff: ignore[non-empty-init-module]

__all__ = (
    "Config",
    "ConfigManager",
    "Container",
    "Level",
    "LevelType",
    "LocaleManager",
    "Logger",
    "LoggingAdapter",
    "Record",
    "decorators",
    "filters",
    "formatters",
    "get_container",
    "get_default_container",
    "get_logger",
    "handlers",
    "install_adapter",
    "processors",
)

__version__ = "0.4.1"


def __register_from_package(package, registry_func) -> None:  # ruff: ignore[non-empty-init-module, unannotated-parameter]
    if not hasattr(package, "__all__"):
        return
    for name in package.__all__:
        cls = getattr(package, name)
        if not isinstance(cls, type):
            continue
        with __suppress(__PARE):
            registry_func(name)(cls)


__register_from_package(filters, __plugins.register_filter)  # ruff: ignore[non-empty-init-module]
__register_from_package(formatters, __plugins.register_formatter)  # ruff: ignore[non-empty-init-module]
__register_from_package(handlers, __plugins.register_handler)  # ruff: ignore[non-empty-init-module]
__register_from_package(processors, __plugins.register_processor)  # ruff: ignore[non-empty-init-module]
