from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from turboprint_logger.core.container import Container
    from turboprint_logger.core.logger.base import Logger
    from turboprint_logger.core.logger.managers import LoggerManagersState
    from turboprint_logger.core.logger.processing import LoggerProcessing

__all__ = ("LoggerBaseState", "LoggerState")


@dataclass(slots=True)
class LoggerBaseState:
    name: str
    logger_id: int
    container: Container
    parent: Logger
    propagate: bool = True


class LoggerState(ABC):
    __slots__ = (
        "_introspection",
        "_logger",
        "_logger_state",
        "_managers_state",
        "_processing",
    )
    _logger: Logger
    _logger_state: LoggerBaseState
    _managers_state: LoggerManagersState
    _processing: LoggerProcessing
