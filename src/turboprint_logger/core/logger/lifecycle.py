from __future__ import annotations

from contextlib import suppress

from turboprint_logger.core.config import Config
from turboprint_logger.core.logger.introspection import apply_config
from turboprint_logger.core.logger.types import LoggerState

__all__ = ("LoggerLifecycleMixin",)


class LoggerLifecycleMixin(LoggerState):
    __slots__ = ()

    def configure(self, config: Config) -> None:
        old_handlers = tuple(self._managers_state.handlers.get())
        apply_config(self._logger_state, self._managers_state, config)
        new_handlers = self._managers_state.handlers.get()
        for handler in old_handlers:
            if handler in new_handlers:
                continue
            with suppress(Exception):
                handler.close()

    def clear(self) -> None:
        self._managers_state.handlers.clear()
        self._managers_state.filters.clear()
        self._managers_state.processors.clear()
        self._managers_state.context.clear()
        self._managers_state.tags.clear()
        self._managers_state.flags.clear()

    def flush(self) -> None:
        for handler in self._managers_state.handlers.get():
            flush = getattr(handler, "flush", None)
            if flush is None:
                continue
            with suppress(Exception):
                flush()

    def shutdown(self) -> None:
        self.flush()
        for handler in tuple(self._managers_state.handlers.get()):
            with suppress(Exception):
                handler.close()
        self._managers_state.status.logger.disable()
        self._managers_state.metrics.reset()
