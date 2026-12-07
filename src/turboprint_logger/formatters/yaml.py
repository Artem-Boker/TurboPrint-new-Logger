from __future__ import annotations

from collections.abc import Iterable

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.base import LibraryImportError
from turboprint_logger.formatters.structured import StructuredFormatter

try:
    from yaml import dump
except ImportError:
    dump = None

__all__ = ("YAMLFormatter",)


class YAMLFormatter(StructuredFormatter):
    def __init__(
        self,
        *,
        include: Iterable[str] | None = None,
        exclude: Iterable[str] | None = None,
        rename: dict[str, str] | None = None,
        sort_keys: bool = False,
    ) -> None:
        if not dump:
            msg = "yaml is not installed"
            raise LibraryImportError(msg)
        super().__init__(
            include=include, exclude=exclude, rename=rename, sort_keys=sort_keys
        )

    def format(self, record: Record) -> str:
        data = self._build_dict(record)
        data = {key: self._default_serializer(value) for key, value in data.items()}
        return dump(data, allow_unicode=True, sort_keys=False)  # pyright: ignore[reportOptionalCall] # ty: ignore[not-callable]
