from __future__ import annotations

from dataclasses import dataclass, field

from turboprint_logger.core.logger._typing import _LoggerState
from turboprint_logger.managers.context import ContextManager
from turboprint_logger.managers.filters import FiltersManager
from turboprint_logger.managers.flags import FlagsManager
from turboprint_logger.managers.formatter import FormatterManager
from turboprint_logger.managers.handlers import HandlersManager
from turboprint_logger.managers.level import LevelManager
from turboprint_logger.managers.metrics import MetricsManager
from turboprint_logger.managers.processors import ProcessorsManager
from turboprint_logger.managers.status import StatusManager
from turboprint_logger.managers.tags import TagsManager

__all__ = ("LoggerManagerAccessorsMixin",)


@dataclass(slots=True)
class LoggerManagersState:
    context: ContextManager = field(default_factory=ContextManager)
    tags: TagsManager = field(default_factory=TagsManager)
    flags: FlagsManager = field(default_factory=FlagsManager)
    filters: FiltersManager = field(default_factory=FiltersManager)
    handlers: HandlersManager = field(default_factory=HandlersManager)
    processors: ProcessorsManager = field(default_factory=ProcessorsManager)
    level: LevelManager = field(default_factory=LevelManager)
    formatter: FormatterManager = field(default_factory=FormatterManager)
    metrics: MetricsManager = field(default_factory=MetricsManager)
    status: StatusManager = field(default_factory=StatusManager)


class LoggerManagerAccessorsMixin(_LoggerState):
    __slots__ = ()

    @property
    def context(self) -> ContextManager:
        return self._managers_state.context

    @property
    def filters(self) -> FiltersManager:
        return self._managers_state.filters

    @property
    def flags(self) -> FlagsManager:
        return self._managers_state.flags

    @property
    def formatter(self) -> FormatterManager:
        return self._managers_state.formatter

    @property
    def handlers(self) -> HandlersManager:
        return self._managers_state.handlers

    @property
    def level(self) -> LevelManager:
        return self._managers_state.level

    @property
    def metrics(self) -> MetricsManager:
        return self._managers_state.metrics

    @property
    def processors(self) -> ProcessorsManager:
        return self._managers_state.processors

    @property
    def status(self) -> StatusManager:
        return self._managers_state.status

    @property
    def tags(self) -> TagsManager:
        return self._managers_state.tags
