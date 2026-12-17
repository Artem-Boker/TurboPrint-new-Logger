from __future__ import annotations

from abc import ABC, abstractmethod

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.interfaces import InterfaceMethodNotImplementedError
from turboprint_logger.translate import t

__all__ = ("Formatter",)


class Formatter(ABC):
    __slots__ = ()

    @abstractmethod
    def format(self, record: Record) -> str:
        msg = t("interfaces.not_implemented", method="Formatter.format")
        raise InterfaceMethodNotImplementedError(msg)

    def __str__(self) -> str:
        return self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"
