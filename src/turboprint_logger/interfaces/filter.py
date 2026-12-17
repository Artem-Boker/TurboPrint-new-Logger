from __future__ import annotations

from abc import ABC, abstractmethod

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.interfaces import InterfaceMethodNotImplementedError
from turboprint_logger.translate import t

__all__ = ("Filter",)


class Filter(ABC):
    __slots__ = ()

    @abstractmethod
    def filter(self, record: Record) -> bool:
        msg = t("interfaces.not_implemented", method="Filter.filter")
        raise InterfaceMethodNotImplementedError(msg)

    def __invert__(self) -> Filter:
        if isinstance(self, _NegatedFilter):
            return self._inner
        return _NegatedFilter(self)

    def __str__(self) -> str:
        return self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"


class _NegatedFilter(Filter):
    __slots__ = ("_inner",)

    def __init__(self, inner: Filter) -> None:
        self._inner = inner

    def filter(self, record: Record) -> bool:
        return not self._inner.filter(record)

    def __invert__(self) -> Filter:
        return self._inner

    def __str__(self) -> str:
        return f"~{self._inner}"

    def __repr__(self) -> str:
        return f"~{self._inner!r}"
