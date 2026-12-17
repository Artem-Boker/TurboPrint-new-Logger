from __future__ import annotations

from collections.abc import Iterable

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.base import LibraryImportError
from turboprint_logger.formatters.structured import StructuredFormatter
from turboprint_logger.translate import t
from turboprint_logger.utils.imports import try_import

__all__ = ("YAMLFormatter",)

dump = try_import("yaml", "dump")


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
            msg = t("common.library_not_installed", library="yaml")
            raise LibraryImportError(msg)
        super().__init__(
            include=include, exclude=exclude, rename=rename, sort_keys=sort_keys
        )

    def format(self, record: Record) -> str:
        data = self._build_dict(record)
        data = {key: self._default_serializer(value) for key, value in data.items()}
        return dump(data, allow_unicode=True, sort_keys=False)  # pyright: ignore[reportOptionalCall] # ty: ignore[not-callable]
