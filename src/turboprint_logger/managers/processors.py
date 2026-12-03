from __future__ import annotations

from turboprint_logger.interfaces import Processor
from turboprint_logger.managers._mixins import CollectionMixin

__all__ = ("ProcessorsManager",)


class ProcessorsManager(CollectionMixin[Processor]):
    pass
