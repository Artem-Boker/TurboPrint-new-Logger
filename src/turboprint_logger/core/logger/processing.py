from __future__ import annotations

from collections.abc import Iterable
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
                        f"Error calling "
                        f"{value.__class__.__name__}.__log__ on {key!r}: {exc}"
                    )
                    continue
                if isinstance(extracted, dict):
                    for sub_key, sub_value in extracted.items():
                        merged[f"{key}.{sub_key}"] = sub_value
                else:
                    write_error(
                        f"{value.__class__.__name__}.__log__ must return dict, got "
                        f"{type(extracted).__name__} for key {key!r}"
                    )
            else:
                merged[key] = value
        return merged

    def process(self, record: Record) -> Record | None:
        global_manager = self._logger_state.container.globals

        processors = list(global_manager.processors.get())
        for logger in self._get_logger_chain():
            processors.extend(logger.processors.get())

        # 1. start processors
        record.unlock()
        record, applied_processors = self._apply_processors(record, processors)
        record.lock()

        try:  # ruff: ignore[too-many-statements-in-try-clause]
            # 2. global filters
            if (
                global_manager.status.global_filters
                and self._logger.status.global_filters
            ) and not self._apply_filters(record, global_manager.filters.get()):
                return None
            # 3. local filters
            if (
                global_manager.status.filters and self._logger.status.filters
            ) and not self._apply_filters(record, self._logger.filters.get()):
                return None
            self._managers_state.metrics.add(record.level)
            # 4. global handlers
            if (
                global_manager.status.global_handlers
                and self._logger.status.global_handlers
            ):
                self._apply_handlers(record, global_manager.handlers.get())
            # 5. local handlers
            if global_manager.status.handlers and self._logger.status.handlers:
                self._apply_handlers(record, self._logger.handlers.get())
        except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
            write_error(f"Error processing record: {exc}")
        finally:
            # 6. end processors
            for processor in reversed(applied_processors):
                try:
                    processor.end(record)
                except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                    write_error(
                        f"Error ending processor {processor.__class__.__name__}: {exc}"
                    )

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
    def _apply_processors(
        record: Record, processors: Iterable[Processor]
    ) -> tuple[Record, list[Processor]]:
        applied_processors: list[Processor] = []
        for processor in processors:
            try:
                result = processor.start(record)
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    f"Error starting processor {processor.__class__.__name__}: {exc}"
                )
                result = None
            if result:
                record = result
            applied_processors.append(processor)
        return record, applied_processors

    @staticmethod
    def _apply_filters(record: Record, filters: Iterable[Filter]) -> bool:
        for filter in filters:  # ruff: ignore[builtin-variable-shadowing]
            try:
                if not filter.filter(record):
                    return False
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(f"Error applying filter {filter.__class__.__name__}: {exc}")
        return True

    @staticmethod
    def _apply_handlers(record: Record, handlers: Iterable[Handler]) -> None:
        for handler in handlers:
            try:
                handler.handle(record)
            except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                write_error(
                    f"Error applying handler {handler.__class__.__name__}: {exc}"
                )
