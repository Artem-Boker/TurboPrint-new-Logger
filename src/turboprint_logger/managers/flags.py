from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from threading import RLock

from turboprint_logger.exceptions.managers import ItemNotFoundError
from turboprint_logger.managers._mixins import TemporaryMixin
from turboprint_logger.translate import t
from turboprint_logger.utils.normalizers import normalize_flag_key

__all__ = ("FlagsManager",)


class FlagsManager(TemporaryMixin[dict[str, bool]]):
    __slots__ = ("_defaults", "_lock", "_var")

    def __init__(self, **flags: bool) -> None:
        self._lock = RLock()
        self._defaults: dict[str, bool] = {
            normalize_flag_key(key): bool(value) for key, value in flags.items()
        }
        self._var: ContextVar[dict[str, bool]] = ContextVar(
            f"turboprint_flags_{id(self)}", default=self._defaults
        )

    def get(self) -> dict[str, bool]:
        return self._var.get().copy()

    def clear(self) -> None:
        self._var.set(self._defaults)

    def update(self, **flags: bool) -> None:
        with self._lock:
            current = self._var.get()
            self._var.set({
                **current,
                **{
                    normalize_flag_key(key): bool(value) for key, value in flags.items()
                },
            })

    def values(self) -> list[bool]:
        return list(self._var.get().values())

    def keys(self) -> list[str]:
        return list(self._var.get().keys())

    def items(self) -> list[tuple[str, bool]]:
        return list(self._var.get().items())

    def is_enabled(self, name: str, default: bool | None = None) -> bool:  # ruff: ignore[boolean-annotated-positional-parameter]
        current = self._var.get()
        if name in current:
            return current[name]
        return self._defaults.get(name, False) if default is None else bool(default)

    def copy(self) -> FlagsManager:
        return FlagsManager(**self._var.get())

    def __copy__(self) -> FlagsManager:
        return self.copy()

    def __contains__(self, name: str) -> bool:
        return name in self._var.get()

    def __iter__(self) -> Iterator[tuple[str, bool]]:
        return iter(list(self._var.get().items()))

    def __getitem__(self, key: str) -> bool:
        key = normalize_flag_key(key)
        return self._var.get()[key]

    def __delitem__(self, key: str) -> None:
        with self._lock:
            key = normalize_flag_key(key)
            current = self._var.get()
            if key not in current:
                raise ItemNotFoundError(t("managers.item_not_found", name=key))
            current.pop(key)
            self._var.set(current)

    def __setitem__(self, key: str, value: bool) -> None:
        with self._lock:
            key = normalize_flag_key(key)
            current = self._var.get()
            self._var.set({**current, key: value})

    @contextmanager
    def temporary(self, *, replace: bool = False, **items: bool):  # ruff: ignore[missing-return-annotation-for-public-function]
        with self._lock:
            if replace:
                new = {
                    normalize_flag_key(key): bool(value) for key, value in items.items()
                }
            else:
                current = self._var.get()
                new = {
                    **current,
                    **{
                        normalize_flag_key(key): bool(value)
                        for key, value in items.items()
                    },
                }
        token = self._var.set(new)
        try:
            yield
        finally:
            self._var.reset(token)

    def __str__(self) -> str:
        return self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(flags={self.keys()})"
