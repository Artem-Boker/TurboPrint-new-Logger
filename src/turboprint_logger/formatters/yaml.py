from __future__ import annotations

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.base import LibraryImportError
from turboprint_logger.formatters.structured import StructuredFormatter

try:
    from yaml import dump
except ImportError as exc:
    msg = "yaml is not installed"
    raise LibraryImportError(msg) from exc

__all__ = ("YAMLFormatter",)


class YAMLFormatter(StructuredFormatter):
    def format(self, record: Record) -> str:
        data = self._build_dict(record)
        data = {key: self._default_serializer(value) for key, value in data.items()}
        return dump(data, allow_unicode=True, sort_keys=False)
