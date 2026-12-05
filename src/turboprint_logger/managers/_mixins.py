from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from threading import Lock, RLock, local
from typing import TypeVar

from turboprint_logger.exceptions.managers import TemporaryMixinError
from turboprint_logger.utils.normalizers import normalize_context_key

__all__ = ("CollectionMixin", "ItemMixin", "TemporaryMixin")
T = TypeVar("T")
_MISSING = object()


class TemporaryMixin[T]:
    __slots__ = ("_enabled", "_item", "_items", "_lock", "_thread_local")
    _lock: Lock | RLock
    _thread_local: local

    @contextmanager
    def temporary(  # noqa: ANN202, C901, PLR0912, PLR0915
        self,
        *args,
        replace: bool = True,
        **kwargs,
    ):
        if not hasattr(self._thread_local, "stack"):
            self._thread_local.stack = []

        with self._lock:
            if hasattr(self, "_enabled"):
                if args:
                    msg = "Status temporary() accepts only keyword arguments."
                    raise TemporaryMixinError(msg)
                unknown = set(kwargs) - {"status"}
                if unknown:
                    names = ", ".join(sorted(unknown))
                    msg = f"Unexpected keyword argument(s): {names}"
                    raise TemporaryMixinError(msg)
                status = kwargs.pop("status", True)
                self._thread_local.stack.append(self._enabled)
                self._enabled = status
            elif hasattr(self, "_item"):
                item = kwargs.pop("item", _MISSING)
                if item is not _MISSING and args:
                    msg = (
                        "Item temporary() accepts either positional or keyword `item`."
                    )
                    raise TemporaryMixinError(msg)
                if item is _MISSING:
                    if len(args) != 1:
                        msg = "Item temporary() accepts exactly one positional item."
                        raise TemporaryMixinError(msg)
                    item = args[0]
                if kwargs:
                    msg = "Item temporary() accepts only `item`."
                    raise TemporaryMixinError(msg)
                self._thread_local.stack.append(self._item)
                self._item = item
            elif hasattr(self, "_items") and isinstance(self._items, list):
                if kwargs:
                    msg = "Collection temporary() accepts only positional items."
                    raise TemporaryMixinError(msg)
                self._thread_local.stack.append(self._items.copy())
                self._items = list(args) if replace else [*self._items, *args]
            elif hasattr(self, "_items") and isinstance(self._items, dict):
                items = kwargs
                if args:
                    msg = "Context temporary() accepts only keyword items."
                    raise TemporaryMixinError(msg)
                normalized = {
                    normalize_context_key(key): value for key, value in items.items()
                }
                self._thread_local.stack.append(self._items.copy())
                self._items = normalized if replace else {**self._items, **normalized}
            else:
                msg = f"{self.__class__.__name__} does not support temporary override."
                raise TemporaryMixinError(msg)

            try:
                yield
            finally:
                if hasattr(self, "_enabled"):
                    self._enabled = self._thread_local.stack.pop()
                elif hasattr(self, "_item"):
                    self._item = self._thread_local.stack.pop()
                else:
                    self._items = self._thread_local.stack.pop()


class CollectionMixin(TemporaryMixin[T]):
    __slots__ = ("_items", "_lock", "_thread_local")
    _items: list[T]  # ty: ignore[incompatible-mutable-override]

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

    def copy(self) -> CollectionMixin[T]:
        with self._lock:
            return CollectionMixin(*self._items)

    def __copy__(self) -> CollectionMixin[T]:
        return self.copy()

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


class ItemMixin(TemporaryMixin[T]):
    __slots__ = ("_item", "_lock", "_thread_local")
    default: T

    def __init__(self, item: T | None = None) -> None:
        self._lock = RLock()
        self._item = item if item is not None else self.default
        self._thread_local = local()

    def get(self) -> T:
        with self._lock:
            return self._item  # pyright: ignore[reportReturnType]

    def set(self, item: T) -> None:
        with self._lock:
            self._item = item

    def copy(self) -> ItemMixin[T]:
        with self._lock:
            return ItemMixin(self._item)

    def __copy__(self) -> ItemMixin[T]:
        return self.copy()

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(item={self._item!s})"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(item={self._item!r})"
