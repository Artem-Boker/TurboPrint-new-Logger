from __future__ import annotations

from src.turboprint_logger.managers._mixins import CollectionMixin
from turboprint_logger.interfaces import Handler

__all__ = ("HandlersManager",)


class HandlersManager(CollectionMixin[Handler]):
    pass
