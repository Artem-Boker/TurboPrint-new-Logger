from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, time
from typing import Any

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter

__all__ = ("StructuredFormatter",)


class StructuredFormatter(Formatter):
    __slots__ = ("exclude", "include", "rename", "sort_keys")

    def __init__(
        self,
        *,
        include: Iterable[str] | None = None,
        exclude: Iterable[str] | None = None,
        rename: dict[str, str] | None = None,
        sort_keys: bool = False,
    ) -> None:
        self.include = set(include) if include else None
        self.exclude = set(exclude or ())
        self.rename = rename or {}
        self.sort_keys = sort_keys

    def _build_dict(self, record: Record) -> dict[str, Any]:
        data = record.to_dict()
        data = {key: value for key, value in data.items() if not key.startswith("_")}
        if self.include:
            data = {key: value for key, value in data.items() if key in self.include}
        data = {key: value for key, value in data.items() if key not in self.exclude}
        data = {self.rename.get(key, key): value for key, value in data.items()}
        return (
            dict(sorted(data.items(), key=lambda x: x[0])) if self.sort_keys else data
        )

    @staticmethod
    def _default_serializer(obj: Any) -> Any:  # noqa: ANN401
        if isinstance(obj, dict):
            return obj
        if isinstance(obj, (datetime, date, time)):
            return obj.isoformat()
        if isinstance(obj, (list, tuple, set, frozenset)):
            return list(obj)
        if isinstance(obj, (int, float)):
            return obj
        return str(obj)
