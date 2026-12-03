from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from inspect import iscoroutinefunction
from itertools import chain
from string import Template
from time import perf_counter
from typing import Any, cast

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger import Logger
from turboprint_logger.decorators._callables import FuncT
from turboprint_logger.utils.reserved import filter_reserved

__all__ = ("event",)


class EventDecorator:
    __slots__ = (
        "arg_parser",
        "default_context",
        "entry_message",
        "error_level",
        "exc_message",
        "exit_message",
        "level",
        "logger",
    )

    def __init__(  # noqa: PLR0913
        self,
        logger: str | Logger | None = None,
        level: LevelType = Level.EVENT,
        error_level: LevelType = Level.ERROR,
        arg_parser: Callable[[Any], str] = repr,
        *,
        entry_message: str = "Calling ${function}(${args})",
        exit_message: str = "${function} returned ${result} in ${duration}s",
        exc_message: str = "${function} raised ${exception} in ${duration}s",
        **default_context,
    ) -> None:
        self.logger = (
            logger
            if isinstance(logger, Logger)
            else Logger.get_logger(logger or "root")
        )
        self.level = level
        self.error_level = error_level
        self.arg_parser = arg_parser
        self.entry_message = Template(entry_message)
        self.exit_message = Template(exit_message)
        self.exc_message = Template(exc_message)
        self.default_context = default_context

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(level={self.level})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"logger={self.logger!r}, "
            f"level={self.level}, "
            f"error_level={self.error_level}, "
            f"default_context={self.default_context!r})"
        )

    def _build_entry_extra(
        self,
        func: FuncT,  # pyright: ignore[reportInvalidTypeVarUse]
        args: tuple[Any],
        kwargs: dict[str, Any],
    ) -> dict[str, Any]:
        arg_parts = chain(
            (self.arg_parser(arg) for arg in args),
            (f"{key}={self.arg_parser(value)}" for key, value in kwargs.items()),
        )
        return filter_reserved(
            {
                **self.default_context,
                "event": "entry",
                "function": func.__name__,
                "args": ", ".join(arg_parts),
            }
        )

    def _build_exit_extra(
        self,
        func: FuncT,  # pyright: ignore[reportInvalidTypeVarUse]
        duration: float,
        result: Any,  # noqa: ANN401
    ) -> dict[str, Any]:
        return filter_reserved(
            {
                **self.default_context,
                "event": "exit",
                "function": func.__name__,
                "duration": str(round(duration, 3)),
                "result": repr(result),
            }
        )

    def _build_exc_extra(
        self,
        func: FuncT,  # pyright: ignore[reportInvalidTypeVarUse]
        duration: float,
        exc: BaseException,
    ) -> dict[str, Any]:
        return filter_reserved(
            {
                **self.default_context,
                "event": "exception",
                "function": func.__name__,
                "duration": str(round(duration, 3)),
                "exception": repr(exc),
            }
        )

    def __call__(self, func: FuncT) -> FuncT:
        if iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args, **kwargs) -> Any:  # noqa: ANN401
                entry_extra = self._build_entry_extra(func, args, kwargs)
                self.logger.log(
                    self.level,
                    self.entry_message.safe_substitute(**entry_extra),
                    context=entry_extra,
                )
                start_time = perf_counter()
                try:
                    result = await func(*args, **kwargs)
                except Exception as exc:
                    duration = perf_counter() - start_time
                    exc_extra = self._build_exc_extra(func, duration, exc)
                    self.logger.log(
                        self.error_level,
                        self.exc_message.safe_substitute(**exc_extra),
                        context=exc_extra,
                    )
                    raise
                duration = perf_counter() - start_time
                exit_extra = self._build_exit_extra(func, duration, result)
                self.logger.log(
                    self.level,
                    self.exit_message.safe_substitute(**exit_extra),
                    context=exit_extra,
                )
                return result

            return cast(FuncT, async_wrapper)

        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:  # noqa: ANN401
            entry_extra = self._build_entry_extra(func, args, kwargs)
            self.logger.log(
                self.level,
                self.entry_message.safe_substitute(**entry_extra),
                context=entry_extra,
            )
            start_time = perf_counter()
            try:
                result = func(*args, **kwargs)
            except Exception as exc:
                duration = perf_counter() - start_time
                exc_extra = self._build_exc_extra(func, duration, exc)
                self.logger.log(
                    self.error_level,
                    self.exc_message.safe_substitute(**exc_extra),
                    context=exc_extra,
                )
                raise
            duration = perf_counter() - start_time
            exit_extra = self._build_exit_extra(func, duration, result)
            self.logger.log(
                self.level,
                self.exit_message.safe_substitute(**exit_extra),
                context=exit_extra,
            )
            return result

        return cast(FuncT, wrapper)


event = EventDecorator
