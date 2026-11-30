from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from threading import RLock, local
from typing import Any, TypeVar

from turboprint_logger.exceptions.managers import ItemNotFoundError
from turboprint_logger.interfaces import Filter, Handler, Processor
from turboprint_logger.managers._mixins import TemporaryMixin
from turboprint_logger.utils.normalizers import normalize_context_key

__all__ = (
    "ContextManager",
    "FiltersManager",
    "HandlersManager",
    "ProcessorsManager",
    "TagsManager",
)

T = TypeVar("T")


class CollectionManager(TemporaryMixin[T]):
    __slots__ = ("_items", "_lock", "_thread_local")

    _items: list[T]

    def __init__(self, *items: T) -> None:
        self._lock = RLock()
        self._items = list(items)
        self._thread_local = local()

    def get(self) -> tuple[T, ...]:
        with self._lock:
            return tuple(self._items)

    def add(self, *items: T) -> None:
        with self._lock:
            self._items.extend(items)

    def remove(self, item: T) -> bool:
        try:
            with self._lock:
                self._items.remove(item)
        except ValueError:
            return False
        return True

    def clear(self) -> None:
        with self._lock:
            self._items.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._items)

    def __iter__(self) -> Iterator[T]:
        with self._lock:
            return iter(self._items.copy())

    def __getitem__(self, index: int) -> T:
        with self._lock:
            return list(self._items)[index]

    def __contains__(self, item: T) -> bool:
        with self._lock:
            return item in self._items

    def __reversed__(self) -> Iterator[T]:
        with self._lock:
            return iter(self._items[::-1])

    def __bool__(self) -> bool:
        with self._lock:
            return bool(self._items)

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(count={len(self._items)})"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(items={self._items!r})"


class FiltersManager(CollectionManager[Filter]):
    pass


class HandlersManager(CollectionManager[Handler]):
    pass


class ProcessorsManager(CollectionManager[Processor]):
    pass


class TagsManager(CollectionManager[str]):
    def get(self) -> set[str]:  # pyright: ignore[reportIncompatibleMethodOverride] # ty:ignore[incompatible-method-override]
        with self._lock:
            return set(self._items.copy())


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
