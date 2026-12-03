from __future__ import annotations

from turboprint_logger.interfaces import Filter
from turboprint_logger.managers._mixins import CollectionMixin

__all__ = ("FiltersManager",)


class FiltersManager(CollectionMixin[Filter]):
    pass
