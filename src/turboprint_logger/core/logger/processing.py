from __future__ import annotations

from collections.abc import Iterable
from itertools import count
from types import FrameType
from typing import TYPE_CHECKING, Any

from turboprint_logger.core.levels import LevelType
from turboprint_logger.core.logger.managers import LoggerManagersState
from turboprint_logger.core.record import ExcInfo, Record
from turboprint_logger.interfaces import Filter, Processor
from turboprint_logger.utils.std import write_error

if TYPE_CHECKING:
    from turboprint_logger.core.logger.base import Logger

__all__ = ("LoggerProcessing",)
_SEQUENCE_COUNTER = count()


class LoggerProcessing:
    __slots__ = ("_logger", "_logger_state", "_managers_state")

    def __init__(self, logger: Logger) -> None:
        self._logger = logger
        self._logger_state = logger._logger_state
        self._managers_state = logger._managers_state

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(logger={self._logger.name})"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(logger={self._logger!r})"

    def build_record(  # noqa: PLR0913, PLR0917
        self,
        level: LevelType,
        message: str,
        tags: list[str] | None,
        flags: dict[str, bool] | None,
        context: dict[str, Any] | None,
        frame: FrameType,
        exception_info: ExcInfo | None,
    ) -> Record:
        return Record(
            message=message,
            level=level,
            logger=self._logger,
            sequence_id=next(_SEQUENCE_COUNTER),
            logger_id=self._logger_state.logger_id,
            file=frame.f_code.co_filename,
            function=frame.f_code.co_name,
            line=frame.f_lineno,
            frame=frame,
            context=self._merge_context(context),
            tags=self._managers_state.tags.get() | set(tags or ()),
            flags=self._managers_state.flags.get() | dict(flags or {}),
            exception_info=exception_info or (None, None, None),
        )

    def _merge_context(self, context: dict[str, Any] | None) -> dict[str, Any]:
        merged: dict[str, Any] = dict(self._managers_state.context.get())
        if not context:
            return merged

        for key, value in context.items():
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

    def process_global(self, record: Record) -> Record | None:
        glob = self._logger_state.container.globals

        new_record = self._apply_processors(glob.processors.get(), record)
        if new_record is None:
            return None

        if not self._managers_state.status.global_filters.get():
            return new_record

        return self._apply_filters(glob.filters, record)

    def process_record(self, record: Record) -> Record | None:
        logger = self._logger
        new_record = self._apply_state(self._managers_state, record)
        if new_record is None:
            return None

        while logger.propagate and logger.parent.name != logger.name:
            new_record = self._apply_state(logger.parent._managers_state, new_record)
            logger = logger.parent
            if new_record is None:
                return None
        return new_record

    @classmethod
    def _apply_state(cls, state: LoggerManagersState, record: Record) -> Record | None:
        new_record = cls._apply_processors(state.processors.get(), record)
        if new_record is None:
            return None

        if not state.status.filters.get():
            return new_record

        return cls._apply_filters(state.filters, new_record)

    @staticmethod
    def _apply_processors(
        processors: Iterable[Processor], record: Record
    ) -> Record | None:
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
    def _apply_filters(filters: Iterable[Filter], record: Record) -> Record | None:
        for f in filters:
            if not f.filter(record):
                return None
        return record
