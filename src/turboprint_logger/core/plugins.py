from __future__ import annotations

from collections.abc import Callable
from importlib.metadata import entry_points
from threading import RLock
from typing import Any, TypeVar

from turboprint_logger.exceptions.core import (
    PluginAlreadyRegisteredError,
    PluginNotFoundError,
    PluginTypeError,
)
from turboprint_logger.interfaces import Filter, Formatter, Handler, Processor
from turboprint_logger.utils.std import write_error

__all__ = (
    "get_filter",
    "get_formatter",
    "get_handler",
    "get_processor",
    "load_entry_points",
    "register_filter",
    "register_formatter",
    "register_handler",
    "register_processor",
)

_HANDLER = TypeVar("_HANDLER", bound=type[Handler])
_FILTER = TypeVar("_FILTER", bound=type[Filter])
_FORMATTER = TypeVar("_FORMATTER", bound=type[Formatter])
_PROCESSOR = TypeVar("_PROCESSOR", bound=type[Processor])

_handlers_lock = RLock()
_filters_lock = RLock()
_formatters_lock = RLock()
_processors_lock = RLock()

_handlers: dict[str, type[Handler]] = {}
_filters: dict[str, type[Filter]] = {}
_formatters: dict[str, type[Formatter]] = {}
_processors: dict[str, type[Processor]] = {}

_ENTRY_POINT_GROUPS: dict[str, tuple[type, dict[str, Any], RLock]] = {
    "turboprint_logger.handlers": (Handler, _handlers, _handlers_lock),
    "turboprint_logger.filters": (Filter, _filters, _filters_lock),
    "turboprint_logger.formatters": (Formatter, _formatters, _formatters_lock),
    "turboprint_logger.processors": (Processor, _processors, _processors_lock),
}


def _register[T: type[Handler | Filter | Formatter | Processor]](
    type_: T,
    lock: RLock,
    dict_: dict[str, T],
    name: str | None = None,
) -> Callable[[T], T]:
    def decorator(cls: T) -> T:
        if not issubclass(cls, type_):
            msg = f"{cls.__name__} must be subclass of {type_.__name__}"
            raise PluginTypeError(msg)
        with lock:
            key = name or cls.__name__
            if key in dict_ and dict_[key] is not cls:
                msg = f"{cls.__name__} '{key}' already registered"
                raise PluginAlreadyRegisteredError(msg)
            dict_[key] = cls
        return cls

    return decorator


def _get[T: type[Handler | Filter | Formatter | Processor]](
    dict_: dict[str, T], type_: T, name: str
) -> T:
    try:
        return dict_[name]
    except KeyError:
        msg = f"Unknown {type_.__name__.lower()}: {name}"
        raise PluginNotFoundError(msg) from None


def register_handler(name: str | None = None) -> Callable[[_HANDLER], _HANDLER]:
    return _register(Handler, _handlers_lock, _handlers, name)  # pyright: ignore[reportReturnType]


def get_handler(name: str) -> type[Handler]:
    return _get(_handlers, Handler, name)


def register_filter(name: str | None = None) -> Callable[[_FILTER], _FILTER]:
    return _register(Filter, _filters_lock, _filters, name)  # pyright: ignore[reportReturnType]


def get_filter(name: str) -> type[Filter]:
    return _get(_filters, Filter, name)


def register_formatter(name: str | None = None) -> Callable[[_FORMATTER], _FORMATTER]:
    return _register(Formatter, _formatters_lock, _formatters, name)  # pyright: ignore[reportReturnType]


def get_formatter(name: str) -> type[Formatter]:
    return _get(_formatters, Formatter, name)


def register_processor(name: str | None = None) -> Callable[[_PROCESSOR], _PROCESSOR]:
    return _register(Processor, _processors_lock, _processors, name)  # pyright: ignore[reportReturnType]


def get_processor(name: str) -> type[Processor]:
    return _get(_processors, Processor, name)


def load_entry_points(*, silent: bool = True) -> dict[str, list[str]]:
    loaded: dict[str, list[str]] = {}

    for group, (base_type, registry, lock) in _ENTRY_POINT_GROUPS.items():
        loaded[group] = []
        eps = entry_points(group=group)

        for ep in eps:
            try:
                cls = ep.load()
            except Exception as exc:
                if not silent:
                    raise
                write_error(
                    f"[turboprint_logger] Failed to load entry point "
                    f"'{ep.name}' from group '{group}': "
                    f"{type(exc).__name__}: {exc}\n"
                )
                continue

            if not (isinstance(cls, type) and issubclass(cls, base_type)):
                msg = (
                    f"[turboprint_logger] Entry point '{ep.name}' in group "
                    f"'{group}' must be a subclass of {base_type.__name__}, "
                    f"got {cls!r}"
                )
                if not silent:
                    raise PluginTypeError(msg)
                write_error(msg + "\n")
                continue

            name = ep.name
            with lock:
                if name in registry:
                    if registry[name] is cls:
                        loaded[group].append(name)
                        continue
                    msg = (
                        f"[turboprint_logger] Entry point '{name}' in group "
                        f"'{group}' conflicts with already registered "
                        f"{registry[name].__name__!r}"
                    )
                    if not silent:
                        raise PluginAlreadyRegisteredError(msg)
                    write_error(msg + "\n")
                    continue
                registry[name] = cls

            loaded[group].append(name)

    return loaded
