from __future__ import annotations

import asyncio
from functools import wraps
from inspect import iscoroutinefunction
from string import Template
from time import sleep
from typing import Any, cast

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger import Logger
from turboprint_logger.decorators._callables import FuncT
from turboprint_logger.exceptions.decorators import (
    RetryLimitExceededError,
    UnknownRetryError,
)
from turboprint_logger.translate import t

__all__ = ("retry",)


class RetryDecorator:
    # Публичный конструктор: позиционные параметры — часть заявленного API.
    __slots__ = (
        "backoff",
        "delay",
        "error_level",
        "error_message",
        "exceptions",
        "logger",
        "max_attempts",
        "success_level",
        "success_message",
        "warning_level",
        "warning_message",
    )

    def __init__(  # ruff: ignore[too-many-parameters, too-many-positional-parameters]
        self,
        max_attempts: int = 3,
        delay: float = 1.0,
        backoff: float = 2.0,
        exceptions: tuple[type[Exception], ...] = (Exception,),
        logger: str | Logger | None = None,
        success_level: LevelType = Level.SUCCESS,
        success_message: str = "${function} succeeded after ${attempt} attempt",
        warning_level: LevelType = Level.WARNING,
        warning_message: str = "Attempt ${attempt} for ${function} failed[${exception_type}]: ${exception}",  # ruff: ignore[line-too-long]
        error_level: LevelType = Level.ERROR,
        error_message: str = "Function ${function} failed after ${attempt} attempt",
    ) -> None:
        self.logger = (
            logger
            if isinstance(logger, Logger)
            else Logger.get_logger(logger or "root")
        )
        self.max_attempts = max(1, max_attempts)
        self.delay = max(0.0, delay)
        self.backoff = max(0.0, backoff)
        self.exceptions = exceptions
        self.success_level = success_level
        self.success_message = Template(success_message)
        self.warning_level = warning_level
        self.warning_message = Template(warning_message)
        self.error_level = error_level
        self.error_message = Template(error_message)

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(max_attempts={self.max_attempts})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"max_attempts={self.max_attempts}, "
            f"delay={self.delay}, "
            f"backoff={self.backoff}, "
            f"exceptions={self.exceptions!r}, "
            f"logger={self.logger!r})"
        )

    def _log_warning(self, func_name: str, attempt: int, exc: Exception) -> None:
        self.logger.log(
            self.warning_level,
            self.warning_message.safe_substitute(
                function=func_name,
                attempt=attempt,
                exception_type=exc.__class__.__name__,
                exception=exc,
            ),
        )

    def _log_success(self, func_name: str, attempt: int) -> None:
        if attempt > 1:
            self.logger.log(
                self.success_level,
                self.success_message.safe_substitute(
                    function=func_name, attempt=attempt
                ),
            )

    def _log_error(self, func_name: str, attempt: int) -> None:
        self.logger.log(
            self.error_level,
            self.error_message.safe_substitute(function=func_name, attempt=attempt),
        )

    @staticmethod
    def _raise_final(func_name: str, last_exc: Exception | None) -> None:
        if last_exc:
            msg = t(
                "decorators.retry_limit_exceeded",
                function=func_name,
                exc_name=last_exc.__class__.__name__,
                exc=last_exc,
            )
            raise RetryLimitExceededError(msg) from last_exc
        msg = t("decorators.retry_unknown")
        raise UnknownRetryError(msg)

    def __call__(self, func: FuncT) -> FuncT:  # ruff: ignore[complex-structure]
        if iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
                attempt = 0
                last_exc: Exception | None = None
                for attempt in range(1, self.max_attempts + 1):
                    try:
                        result = await func(*args, **kwargs)
                        self._log_success(func.__name__, attempt)
                    except self.exceptions as exc:
                        last_exc = exc
                        self._log_warning(
                            func.__name__,
                            attempt,
                            exc,
                        )
                        if attempt < self.max_attempts:
                            await asyncio.sleep(
                                self.delay * (self.backoff ** (attempt - 1))
                            )
                    else:
                        return result
                self._log_error(func.__name__, attempt)
                self._raise_final(func.__name__, last_exc)
                return None

            return cast(FuncT, async_wrapper)

        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
            attempt = 0
            last_exc: Exception | None = None
            for attempt in range(1, self.max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    self._log_success(func.__name__, attempt)
                except self.exceptions as exc:
                    last_exc = exc
                    self._log_warning(
                        func.__name__,
                        attempt,
                        exc,
                    )
                    if attempt < self.max_attempts:
                        sleep(self.delay * (self.backoff ** (attempt - 1)))
                else:
                    return result
            self._log_error(func.__name__, attempt)
            self._raise_final(func.__name__, last_exc)
            return None

        return cast(FuncT, wrapper)


retry = RetryDecorator
