from __future__ import annotations

from .base import CoreException
from .container import ContainerException, ContainerInstantiationError
from .levels import (
    InvalidLevelColorError,
    InvalidLevelEmojiError,
    InvalidLevelError,
    InvalidLevelTypeError,
    LevelException,
    LevelNameAlreadyExistsError,
    LevelValueAlreadyExistsError,
    NegativeLevelError,
)
from .logger.base import LoggerException, LoggerInstantiationError
from .plugins import (
    PluginAlreadyRegisteredError,
    PluginException,
    PluginNotFoundError,
    PluginTypeError,
)
from .record import RecordException, RecordMutationError

__all__ = (
    "ContainerException",
    "ContainerInstantiationError",
    "CoreException",
    "InvalidLevelColorError",
    "InvalidLevelEmojiError",
    "InvalidLevelError",
    "InvalidLevelTypeError",
    "LevelException",
    "LevelNameAlreadyExistsError",
    "LevelValueAlreadyExistsError",
    "LoggerException",
    "LoggerInstantiationError",
    "NegativeLevelError",
    "PluginAlreadyRegisteredError",
    "PluginException",
    "PluginNotFoundError",
    "PluginTypeError",
    "RecordException",
    "RecordMutationError",
)
