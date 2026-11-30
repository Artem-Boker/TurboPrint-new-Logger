from __future__ import annotations

from src.turboprint_logger.managers._mixins import CollectionMixin
from turboprint_logger.interfaces import Processor

__all__ = ("ProcessorsManager",)


class ProcessorsManager(CollectionMixin[Processor]):
    pass
