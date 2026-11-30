from __future__ import annotations

from turboprint_logger.managers._mixins import CollectionMixin

__all__ = ("TagsManager",)


class TagsManager(CollectionMixin[str]):
    def get(self) -> set[str]:  # pyright: ignore[reportIncompatibleMethodOverride] # ty:ignore[incompatible-method-override]
        with self._lock:
            return set(self._items.copy())
