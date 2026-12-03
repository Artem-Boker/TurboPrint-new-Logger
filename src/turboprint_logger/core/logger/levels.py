from __future__ import annotations

from sys import _getframe, exc_info
from types import FrameType
from typing import Any

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger._typing import _LoggerState
from turboprint_logger.core.record import ExcInfo, Record

__all__ = ("LoggerLevelMixin",)
_LOGGER_PREFIX = "turboprint_logger"


def _get_frame() -> FrameType:
    frame = _getframe()
    while frame is not None:
        module = frame.f_globals.get("__name__", "")
        if isinstance(module, str) and not module.startswith(_LOGGER_PREFIX):
            return frame
        frame = frame.f_back
    return _getframe()


class LoggerLevelMixin(_LoggerState):
    __slots__ = ()

    def log(  # noqa: PLR0913
        self,
        level: LevelType,
        message: str,
        *,
        tags: list[str] | None = None,
        flags: dict[str, bool] | None = None,
        context: dict[str, Any] | None = None,
        exception_info: ExcInfo | None = None,
    ) -> Record | None:
        if not self._managers_state.status.logger.get():
            return None
        if not self._managers_state.level.passed_level(level):
            return None

        record = self._processing.build_record(
            level, message, tags, flags, context, _get_frame(), exception_info
        )

        record = self._processing.process_global(record)
        if record is None:
            return None

        record = self._processing.process_record(record)
        if record is None:
            return None

        self._managers_state.metrics.add(record.level)

        if self._managers_state.status.global_handlers.get():
            self._introspection.dispatch_handlers(
                self._logger_state.container.globals.handlers, record
            )

        self._introspection.dispatch_chain(record)

        return record

    def debug(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        flags: dict[str, bool] | None = None,
        context: dict[str, Any] | None = None,
        exception_info: ExcInfo | None = None,
    ) -> Record | None:
        return self.log(
            Level.DEBUG,
            message,
            tags=tags,
            flags=flags,
            context=context,
            exception_info=exception_info,
        )

    def info(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        flags: dict[str, bool] | None = None,
        context: dict[str, Any] | None = None,
        exception_info: ExcInfo | None = None,
    ) -> Record | None:
        return self.log(
            Level.INFO,
            message,
            tags=tags,
            flags=flags,
            context=context,
            exception_info=exception_info,
        )

    def warning(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        flags: dict[str, bool] | None = None,
        context: dict[str, Any] | None = None,
        exception_info: ExcInfo | None = None,
    ) -> Record | None:
        return self.log(
            Level.WARNING,
            message,
            tags=tags,
            flags=flags,
            context=context,
            exception_info=exception_info,
        )

    def error(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        flags: dict[str, bool] | None = None,
        context: dict[str, Any] | None = None,
        exception_info: ExcInfo | None = None,
    ) -> Record | None:
        return self.log(
            Level.ERROR,
            message,
            tags=tags,
            flags=flags,
            context=context,
            exception_info=exception_info,
        )

    def critical(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        flags: dict[str, bool] | None = None,
        context: dict[str, Any] | None = None,
        exception_info: ExcInfo | None = None,
    ) -> Record | None:
        return self.log(
            Level.CRITICAL,
            message,
            tags=tags,
            flags=flags,
            context=context,
            exception_info=exception_info,
        )

    def exception(
        self,
        message: str,
        *,
        tags: list[str] | None = None,
        flags: dict[str, bool] | None = None,
        context: dict[str, Any] | None = None,
    ) -> Record | None:
        return self.log(
            Level.ERROR,
            message,
            tags=tags,
            flags=flags,
            context=context,
            exception_info=exc_info(),
        )
