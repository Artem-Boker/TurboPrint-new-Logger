from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, is_dataclass
from itertools import count
from types import FrameType
from typing import TYPE_CHECKING, Any

from turboprint_logger.core.levels import LevelType
from turboprint_logger.core.record import ExcInfo, Record
from turboprint_logger.interfaces import Filter, Handler, Processor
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

    def build_record(  # ruff: ignore[too-many-parameters, too-many-positional-parameters]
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
                except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                    write_error(
                        "processing.log_method_failed",
                        class_name=value.__class__.__name__,
                        key=repr(key),
                        exc=exc,
                    )
                    continue
                if isinstance(extracted, dict):
                    for sub_key, sub_value in extracted.items():
                        merged[f"{key}.{sub_key}"] = sub_value
                else:
                    write_error(
                        "processing.log_method_not_dict",
                        class_name=value.__class__.__name__,
                        type_name=type(extracted).__name__,
                        key=repr(key),
                    )
            elif is_dataclass(value):
                merged[key] = value if isinstance(value, type) else asdict(value)
            else:
                merged[key] = value
        return merged

    def process(self, record: Record) -> Record | None:
        glob_manager = self._logger_state.container.globals
        glob_status = glob_manager.status

        processors = list(glob_manager.processors.get())
        if glob_manager.propagate:
            for logger in self._get_logger_chain():
                processors.extend(logger.processors.get())
        else:
            processors.extend(self._logger.processors.get())

        # 1. start processors
        record._unlock()
        record, applied_processors = self._apply_start_processors(record, processors)
        record._lock()
        # 2. global filters
        if (
            glob_status.global_filters and self._logger.status.global_filters
        ) and not self._apply_filters(record, glob_manager.filters.get()):
            return None
        # 3. propagation filters
        if glob_status.filters:
            for logger in self._get_logger_chain():
                if logger.status.filters and not self._apply_filters(
                    record, logger.filters.get()
                ):
                    return None
        # 4. add metrics
        self._managers_state.metrics.add(record.level)
        # 5. global handlers
        if glob_status.global_handlers and self._logger.status.global_handlers:
            self._apply_handlers(record, glob_manager.handlers.get())
        # 6. local handlers
        if glob_status.handlers and self._logger.status.handlers:
            self._apply_handlers(record, self._logger.handlers.get())
        # 7. end processors
        self._apply_end_processors(record, reversed(applied_processors))

        return record

    def _get_logger_chain(self) -> list[Logger]:
        logger_chain = []
        logger = self._logger
        while logger.propagate and logger.parent.name != logger.name:
            logger_chain.append(logger)
            logger = logger.parent
        logger_chain.append(logger)
        return logger_chain

    @staticmethod
    def _apply_start_processors(
        record: Record, processors: Iterable[Processor]
    ) -> tuple[Record, list[Processor]]:
        applied_processors: list[Processor] = []
        for processor in processors:
            try:
                result = processor.start(record)
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    "processing.processor_start_failed",
                    class_name=processor.__class__.__name__,
                    exc=exc,
                )
                result = None
            if result:
                record = result
            applied_processors.append(processor)
        return record, applied_processors

    @staticmethod
    def _apply_end_processors(record: Record, processors: Iterable[Processor]) -> None:
        for processor in processors:
            try:
                processor.end(record)
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    "processing.processor_end_failed",
                    class_name=processor.__class__.__name__,
                    exc=exc,
                )

    @staticmethod
    def _apply_filters(record: Record, filters: Iterable[Filter]) -> bool:
        for filter in filters:  # ruff: ignore[builtin-variable-shadowing]
            try:
                if not filter.filter(record):
                    return False
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    "processing.filter_failed",
                    class_name=filter.__class__.__name__,
                    exc=exc,
                )
        return True

    @staticmethod
    def _apply_handlers(record: Record, handlers: Iterable[Handler]) -> None:
        for handler in handlers:
            try:
                handler.handle(record)
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    "processing.handler_failed",
                    class_name=handler.__class__.__name__,
                    exc=exc,
                )
