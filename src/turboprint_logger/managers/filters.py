from __future__ import annotations

from src.turboprint_logger.managers._mixins import CollectionMixin
from turboprint_logger.interfaces import Filter

__all__ = ("FiltersManager",)


class FiltersManager(CollectionMixin[Filter]):
    pass
