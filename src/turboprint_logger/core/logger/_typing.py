from __future__ import annotations

from abc import ABC
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from turboprint_logger.core.container import Container
    from turboprint_logger.core.logger.base import Logger
    from turboprint_logger.core.logger.introspection import LoggerIntrospection
    from turboprint_logger.core.logger.managers import LoggerManagersState
    from turboprint_logger.core.logger.processing import LoggerProcessing

__all__ = ("_LoggerBaseState", "_LoggerState")


class _LoggerBaseState:
    __slots__ = ("container", "logger_id", "name", "parent", "propagate")

    def __init__(
        self,
        name: str,
        logger_id: int,
        container: Container,
        parent: Logger,
        *,
        propagate: bool = True,
    ) -> None:
        self.name = name
        self.logger_id = logger_id
        self.container = container
        self.propagate = propagate
        self.parent = parent


class _LoggerState(ABC):
    __slots__ = (
        "_introspection",
        "_logger",
        "_logger_state",
        "_managers_state",
        "_processing",
    )
    _logger: Logger
    _logger_state: _LoggerBaseState
    _managers_state: LoggerManagersState
    _processing: LoggerProcessing
    _introspection: LoggerIntrospection
