from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from turboprint_logger.exceptions.managers import ItemNotFoundError
from turboprint_logger.managers._mixins import TemporaryMixin
from turboprint_logger.utils.normalizers import normalize_context_key

__all__ = ("ContextManager",)


class ContextManager(TemporaryMixin[dict]):
    __slots__ = ("_var",)

    def __init__(self, **items) -> None:
        self._var: ContextVar[dict[str, Any]] = ContextVar(
            f"turboprint_context_{id(self)}"
        )
        self._var.set(
            {normalize_context_key(key): value for key, value in items.items()}
        )

    def get(self) -> dict[str, Any]:
        return self._var.get().copy()

    def clear(self) -> None:
        self._var.set({})

    def update(self, **items) -> None:
        current = self._var.get()
        self._var.set(
            {
                **current,
                **{normalize_context_key(key): value for key, value in items.items()},
            }
        )

    def values(self) -> list[Any]:
        return list(self._var.get().values())

    def keys(self) -> list[str]:
        return list(self._var.get().keys())

    def items(self) -> list[tuple[str, Any]]:
        return list(self._var.get().items())

    def __iter__(self) -> Iterator[tuple[str, Any]]:
        return iter(list(self._var.get().items()))

    def __getitem__(self, key: str) -> Any:  # noqa: ANN401
        key = normalize_context_key(key)
        return self._var.get()[key]

    def __delitem__(self, key: str) -> None:
        key = normalize_context_key(key)
        current = self._var.get()
        if key not in current:
            raise ItemNotFoundError(key)
        del current[key]
        self._var.set(current)

    def __setitem__(self, key: str, value: Any) -> None:  # noqa: ANN401
        key = normalize_context_key(key)
        current = self._var.get()
        self._var.set({**current, key: value})

    @contextmanager
    def temporary(self, *, replace: bool = False, **items):  # noqa: ANN201
        if replace:
            new = {normalize_context_key(key): value for key, value in items.items()}
        else:
            current = self._var.get()
            new = {
                **current,
                **{normalize_context_key(key): value for key, value in items.items()},
            }
        token = self._var.set(new)
        try:
            yield
        finally:
            self._var.reset(token)

    def __str__(self) -> str:
        return self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(items={self.keys()})"
