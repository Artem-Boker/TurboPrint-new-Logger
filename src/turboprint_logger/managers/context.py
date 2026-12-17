from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from turboprint_logger.exceptions.managers import ItemNotFoundError
from turboprint_logger.managers._mixins import TemporaryMixin
from turboprint_logger.translate import t
from turboprint_logger.utils.normalizers import normalize_context_key

__all__ = ("ContextManager",)


class ContextManager(TemporaryMixin[dict]):
    __slots__ = ("_var",)

    def __init__(self, **items) -> None:
        self._var: ContextVar[dict[str, Any]] = ContextVar(
            f"turboprint_context_{id(self)}"
        )
        self._var.set({
            normalize_context_key(key): value for key, value in items.items()
        })

    def _snapshot(self) -> dict[str, Any]:
        return dict(self._var.get({}))

    def get(self) -> dict[str, Any]:
        return self._snapshot()

    def clear(self) -> None:
        self._var.set({})

    def update(self, **items) -> None:
        current = self._snapshot()
        self._var.set({
            **current,
            **{normalize_context_key(key): value for key, value in items.items()},
        })

    def values(self) -> list[Any]:
        return list(self._snapshot().values())

    def keys(self) -> list[str]:
        return list(self._snapshot().keys())

    def items(self) -> list[tuple[str, Any]]:
        return list(self._snapshot().items())

    def copy(self) -> ContextManager:
        return ContextManager(**self.get())

    def __copy__(self) -> ContextManager:
        return self.copy()

    def __iter__(self) -> Iterator[tuple[str, Any]]:
        return iter(list(self._snapshot().items()))

    def __getitem__(self, key: str) -> Any:  # ruff: ignore[any-type]
        key = normalize_context_key(key)
        return self._snapshot()[key]

    def __delitem__(self, key: str) -> None:
        key = normalize_context_key(key)
        current = self._snapshot()
        if key not in current:
            raise ItemNotFoundError(t("managers.item_not_found", name=key))
        current.pop(key)
        self._var.set(current)

    def __setitem__(self, key: str, value: Any) -> None:  # ruff: ignore[any-type]
        key = normalize_context_key(key)
        current = self._snapshot()
        self._var.set({**current, key: value})

    @contextmanager
    def temporary(self, *, replace: bool = False, **items):  # ruff: ignore[missing-return-annotation-for-public-function]
        if replace:
            new = {normalize_context_key(key): value for key, value in items.items()}
        else:
            current = self._snapshot()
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
