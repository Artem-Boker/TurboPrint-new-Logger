from __future__ import annotations

import re
from collections.abc import Iterable

from turboprint_logger.exceptions.utils import (
    InvalidContainerNameError,
    InvalidContextKeyError,
    InvalidFlagKeyError,
    InvalidLevelNameError,
    InvalidLoggerNameError,
    NormalizerException,
)
from turboprint_logger.translate import t

__all__ = (
    "normalize_container_name",
    "normalize_context_key",
    "normalize_flag_key",
    "normalize_level_name",
    "normalize_logger_name",
)

_RESERVED_CONTAINER_NAMES = ("logging",)
_RESERVED_LOGGER_NAMES = ()
_RESERVED_LEVEL_NAMES = ()
_RESERVED_CONTEXT_KEYS = ()
_RESERVED_FLAG_KEYS = ()

_PATTERN_CONTAINER = re.compile(r"[a-z0-9_-]+", re.IGNORECASE)
_PATTERN_LOGGER = re.compile(r"[a-z0-9_.-]+", re.IGNORECASE)
_PATTERN_LEVEL = re.compile(r"[a-z0-9_-]+", re.IGNORECASE)
_PATTERN_CONTEXT = re.compile(r"[a-z0-9_-]+", re.IGNORECASE)
_PATTERN_FLAG = re.compile(r"[a-z0-9_-]+", re.IGNORECASE)

_BAD_BOUNDARIES = re.compile(r"^[_.-]|[_.-]$", re.IGNORECASE)
_BAD_DOUBLE = re.compile(r"[_.-]{2,}", re.IGNORECASE)


def _normalize(  # ruff: ignore[too-many-parameters]
    error_message: str,
    exception_type: type[NormalizerException],
    reserved: Iterable[str],
    name: str,
    pattern: re.Pattern,
    *,
    upper: bool = True,
) -> str:
    name = name.strip().upper() if upper else name.strip().lower()
    if name in reserved:
        msg = t("utils.reserved_name", kind=t(f"utils.{error_message}"), name=name)
        raise exception_type(msg)
    returned = True
    if not name:
        returned = False
    if not pattern.fullmatch(name):
        returned = False
    if _BAD_BOUNDARIES.search(name):
        returned = False
    if _BAD_DOUBLE.search(name):
        returned = False

    if returned:
        return name

    msg = t("utils.invalid_name", kind=t(f"utils.{error_message}"), name=name)
    raise exception_type(msg)


def normalize_container_name(name: str) -> str:
    return _normalize(
        "container_name",
        InvalidContainerNameError,
        _RESERVED_CONTAINER_NAMES,
        name,
        _PATTERN_CONTAINER,
        upper=False,
    )


def normalize_logger_name(name: str) -> str:
    return _normalize(
        "logger_name",
        InvalidLoggerNameError,
        _RESERVED_LOGGER_NAMES,
        name,
        _PATTERN_LOGGER,
        upper=False,
    )


def normalize_level_name(name: str) -> str:
    return _normalize(
        "level_name",
        InvalidLevelNameError,
        _RESERVED_LEVEL_NAMES,
        name,
        _PATTERN_LEVEL,
        upper=True,
    )


def normalize_context_key(key: str) -> str:
    return _normalize(
        "context_key",
        InvalidContextKeyError,
        _RESERVED_CONTEXT_KEYS,
        key,
        _PATTERN_CONTEXT,
        upper=False,
    )


def normalize_flag_key(key: str) -> str:
    return _normalize(
        "flag_key",
        InvalidFlagKeyError,
        _RESERVED_FLAG_KEYS,
        key,
        _PATTERN_FLAG,
        upper=False,
    )
