from __future__ import annotations

from functools import wraps
from inspect import iscoroutinefunction
from string import Template
from typing import Any, cast

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger import Logger
from turboprint_logger.decorators._callables import FuncT

__all__ = ("deprecated",)


class DeprecatedDecorator:
    __slots__ = ("level", "logger", "message")

    def __init__(
        self,
        message: str = "The ${function} function has been deprecated and will be removed in a future release.",  # ruff: ignore[line-too-long]
        logger: str | Logger | None = None,
        level: LevelType = Level.WARNING,
    ) -> None:
        self.logger = (
            logger
            if isinstance(logger, Logger)
            else Logger.get_logger(logger or "root")
        )
        self.message = Template(message)
        self.level = level

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(level={self.level})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"logger={self.logger!r}, "
            f"message={self.message!r}, "
            f"level={self.level!r})"
        )

    def __call__(self, func: FuncT) -> FuncT:
        if iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
                self.logger.log(
                    self.level, self.message.safe_substitute(function=func.__name__)
                )
                return await func(*args, **kwargs)

            return cast(FuncT, async_wrapper)

        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
            self.logger.log(
                self.level, self.message.safe_substitute(function=func.__name__)
            )
            return func(*args, **kwargs)

        return cast(FuncT, wrapper)


deprecated = DeprecatedDecorator
