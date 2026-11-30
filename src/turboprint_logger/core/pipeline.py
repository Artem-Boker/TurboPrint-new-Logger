"""Record-building and processing pipeline, decoupled from the facade."""

from __future__ import annotations

import sys
from itertools import count
from types import FrameType
from typing import TYPE_CHECKING, Any

from turboprint_logger.core.levels import LevelType
from turboprint_logger.core.record import ExcInfo, Record
from turboprint_logger.utils.std import write_error

if TYPE_CHECKING:
    from collections.abc import Iterable

    from turboprint_logger.core.logger import Logger
    from turboprint_logger.core.state import LoggerState
    from turboprint_logger.interfaces import Filter, Handler, Processor

__all__ = ("LoggerPipeline",)

_TRACE_COUNTER = count()


class LoggerPipeline:
    """Build → process → dispatch for a single log call."""

    __slots__ = ("_logger", "_state")

    def __init__(self, state: LoggerState, logger: Logger) -> None:
        self._state = state
        self._logger = logger

    # ------------------------------------------------------------------ #
    # Public entry point
    # ------------------------------------------------------------------ #
    def log(  # noqa: PLR0913
        self,
        level: LevelType,
        message: str,
        *,
        tags: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        stacklevel: int = 2,
        exc_info: ExcInfo | None = None,
    ) -> None:
        state = self._state

        # Master switch: StatusManager.logger отключает логгер полностью.
        if not state.status.logger.get():
            return
        if not state.level.passed_level(level):
            return

        # ``stacklevel`` уже учитывает кадр фасада (см. Logger).
        try:
            frame = sys._getframe(stacklevel)
        except ValueError:
            frame = sys._getframe(1)

        record = self._build_record(level, message, tags, extra, frame, exc_info)

        # 1) Глобальные процессоры + глобальные фильтры (один раз на origin).
        record = self._process_global(record)
        if record is None:
            return

        # 2) Локальные процессоры + фильтры, поднимаясь по цепочке родителей.
        record = self._process_record(record)
        if record is None:
            return

        # 3) Метрики — ровно один инкремент на принятую запись.
        state.metrics.add(level)

        # 4) Глобальные хендлеры — единожды на origin.
        if state.status.global_handlers.get():
            self._dispatch_handlers(state.container.globals.handlers, record)

        # 5) Собственные + propagate-обработчики.
        self._dispatch_chain(record)

    # ------------------------------------------------------------------ #
    # Record construction
    # ------------------------------------------------------------------ #
    def _build_record(  # noqa: PLR0913, PLR0917
        self,
        level: LevelType,
        message: str,
        tags: list[str] | None,
        extra: dict[str, Any] | None,
        frame: FrameType,
        exc_info: ExcInfo | None,
    ) -> Record:
        state = self._state
        return Record(
            message=message,
            level=level,
            logger=self._logger,
            sequence_id=next(_TRACE_COUNTER),
            logger_id=state.logger_id,
            file=frame.f_code.co_filename,
            function=frame.f_code.co_name,
            line=frame.f_lineno,
            context=self._merge_context(extra),
            tags=state.tags.get() | set(tags or ()),
            exception_info=exc_info or (None, None, None),
        )

    def _merge_context(self, extra: dict[str, Any] | None) -> dict[str, Any]:
        """Merge manager context with ``extra``, expanding ``__log__`` values."""
        merged: dict[str, Any] = dict(self._state.context.get())
        if not extra:
            return merged

        for key, value in extra.items():
            if hasattr(value, "__log__"):
                try:
                    extracted = value.__log__()
                except Exception as exc:  # noqa: BLE001
                    write_error(f"Error calling __log__ on {key!r}: {exc}\n")
                    continue
                if isinstance(extracted, dict):
                    for sub_key, sub_value in extracted.items():
                        merged[f"{key}.{sub_key}"] = sub_value
                else:
                    write_error(
                        f"__log__ must return dict, got "
                        f"{type(extracted).__name__} for key {key!r}\n"
                    )
            else:
                merged[key] = value
        return merged

    # ------------------------------------------------------------------ #
    # Processing helpers
    # ------------------------------------------------------------------ #
    def _process_global(self, record: Record) -> Record | None:
        glob = self._state.container.globals

        new_record = self._apply_processors(glob.processors.get(), record)
        if new_record is None:
            return None

        # Глобальные фильтры отключаются StatusManager.global_filters.
        if not self._state.status.global_filters.get():
            return new_record

        return self._apply_filters(glob.filters, record)

    def _process_record(self, record: Record) -> Record | None:
        """Apply local processors/filters, walking up the parent chain."""
        state = self._state
        new_record = self._apply_state(state, record)
        if new_record is None:
            return None

        while state.propagate and state.parent is not None:
            state = state.parent._state
            new_record = self._apply_state(state, new_record)
            if new_record is None:
                return None
        return new_record

    @classmethod
    def _apply_state(cls, state: LoggerState, record: Record) -> Record | None:
        new_record = cls._apply_processors(state.processors.get(), record)
        if new_record is None:
            return None

        # Локальные фильтры отключаются StatusManager.filters.
        if not state.status.filters.get():
            return new_record

        return cls._apply_filters(state.filters, new_record)

    @staticmethod
    def _apply_processors(
        processors: Iterable[Processor],
        record: Record,
    ) -> Record | None:
        """Run ``start()`` L→R and ``end()`` R→L on copies of the record."""
        started: list[Processor] = []
        for processor in processors:
            result = processor.start(record.copy())
            if result is None:
                return None
            record = result
            started.append(processor)

        for processor in reversed(started):
            result = processor.end(record.copy())
            if result is None:
                return None
            record = result
        return record

    @staticmethod
    def _apply_filters(
        filters: Iterable[Filter],
        record: Record,
    ) -> Record | None:
        for f in filters:
            if not f.filter(record):
                return None
        return record

    # ------------------------------------------------------------------ #
    # Dispatch
    # ------------------------------------------------------------------ #
    def _dispatch_chain(self, record: Record) -> None:
        """Dispatch to own handlers, then propagate to parent if allowed."""
        state = self._state

        if state.status.handlers.get():
            self._dispatch_handlers(state.handlers, record)

        # Пропагация применяет процессоры/фильтры родителей (см. _process_record),
        # но не диспатчит их обработчики — иначе записи дублируются.

    @staticmethod
    def _dispatch_handlers(
        handlers: Iterable[Handler],
        record: Record,
    ) -> None:
        for handler in handlers:
            try:
                handler.handle(record)
            except Exception as exc:  # noqa: BLE001 — logging must not crash
                write_error(f"{type(exc).__name__}[{type(handler).__name__}]: {exc}\n")
