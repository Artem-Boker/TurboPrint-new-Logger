from __future__ import annotations

from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.interfaces import Formatter
from turboprint_logger.managers._mixins import ItemMixin

__all__ = ("FormatterManager",)


class FormatterManager(ItemMixin[Formatter]):
    default = SimpleFormatter()
