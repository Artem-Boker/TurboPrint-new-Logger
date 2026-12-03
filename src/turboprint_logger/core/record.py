from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from os import getpid
from socket import gethostname
from sys import _getframe
from threading import get_ident
from types import FrameType, TracebackType
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from turboprint_logger.core.levels import LevelType
    from turboprint_logger.core.logger import Logger

__all__ = ("Record",)

_HOSTNAME = gethostname()
type ExcInfo = (
    tuple[type[BaseException], BaseException, TracebackType] | tuple[None, None, None]
)


@dataclass(slots=True)
class Record:
    message: str
    level: LevelType
    logger: Logger
    sequence_id: int
    logger_id: int
    file: str
    function: str
    line: int
    frame: FrameType = field(default_factory=_getframe)
    date_time: datetime = field(default_factory=lambda: datetime.now(UTC))
    context: dict[str, Any] = field(default_factory=dict)
    tags: set[str] = field(default_factory=set)
    flags: dict[str, bool] = field(default_factory=dict)
    host_name: str = field(default=_HOSTNAME)
    process_id: int = field(default_factory=getpid)
    thread_id: int = field(default_factory=get_ident)
    exception_info: ExcInfo = field(default=(None, None, None))

    @property
    def enabled_flags(self) -> set[str]:
        return {name for name, enabled in self.flags.items() if enabled}

    @property
    def disabled_flags(self) -> set[str]:
        return {name for name, enabled in self.flags.items() if not enabled}

    def copy(self) -> Record:
        return replace(
            self,
            context=self.context.copy(),
            tags=self.tags.copy(),
            exception_info=tuple(self.exception_info),
        )

    def __copy__(self) -> Record:
        return self.copy()

    def __deepcopy__(self, memo: object) -> Record:
        return self.copy()

    def __str__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"message={self.message}, "
            f"level={self.level}, "
            f"logger={self.logger})"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"message={self.message}, "
            f"level={self.level!r}, "
            f"logger={self.logger!r}, "
            f"sequence_id={self.sequence_id}, "
            f"logger_id={self.logger_id}, "
            f"context_keys={tuple(self.context.keys())}, "
            f"tags={tuple(self.tags)}, "
            f"enabled_flags={self.enabled_flags}, "
            f"disabled_flags={self.disabled_flags}, "
            f"file={self.file}, "
            f"function={self.function}, "
            f"line={self.line}, "
            f"host_name={self.host_name!r}, "
            f"process_id={self.process_id}, "
            f"thread_id={self.thread_id}, "
            f"exception_info={self.exception_info})"
        )
