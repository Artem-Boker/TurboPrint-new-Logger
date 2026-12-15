from __future__ import annotations

from importlib import import_module
from sys import modules
from typing import Any

__all__ = ("OPTIONAL", "try_import")

# Имена модулей, которые библиотека пробовала импортировать через try_import
OPTIONAL: set[str] = set()

_KNOWN_AVAILABLE: set[tuple[str, str | None]] = set()
_KNOWN_UNAVAILABLE: set[tuple[str, str | None]] = set()


def try_import(module: str, name: str | None = None) -> Any | None:  # ruff: ignore[any-type]
    OPTIONAL.add(module.partition(".")[0])
    key = (module, name)

    if key in _KNOWN_UNAVAILABLE:
        return None
    if key in _KNOWN_AVAILABLE:
        mod = modules[module]
        return mod if name is None else getattr(mod, name)

    try:
        mod = modules[module] if module in modules else import_module(module)
    except ImportError:
        _KNOWN_UNAVAILABLE.add(key)
        return None

    if name is None:
        result = mod
    else:
        result = getattr(mod, name, None)
        if result is None:
            _KNOWN_UNAVAILABLE.add(key)
            return None

    _KNOWN_AVAILABLE.add(key)
    return result
