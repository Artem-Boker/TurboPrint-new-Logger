from __future__ import annotations

from turboprint_logger.interfaces import Handler
from turboprint_logger.managers._mixins import CollectionMixin

__all__ = ("HandlersManager",)


class HandlersManager(CollectionMixin[Handler]):
    pass
