from __future__ import annotations

from dataclasses import fields
from datetime import date, datetime, time
from typing import Any

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter

try:
    import orjson

    JSON_MODULE = "orjson"
except ImportError:
    try:
        from msgspec.json import Encoder

        JSON_MODULE = "msgspec"
    except ImportError:
        try:
            from ujson import dumps
        except ImportError:
            from json import dumps
        JSON_MODULE = "json"

__all__ = ("JSONFormatter",)


class JSONFormatter(Formatter):
    __slots__ = (
        "_encoder",
        "_orjson_option",
        "exclude",
        "include",
        "rename",
        "sort_keys",
    )

    def __init__(
        self,
        *,
        include: list[str] | None = None,
        exclude: list[str] | None = None,
        rename: dict[str, str] | None = None,
        sort_keys: bool = False,
    ) -> None:
        self.include = set(include) if include else None
        self.exclude = set(exclude) if exclude else None
        self.rename = rename or {}
        self.sort_keys = sort_keys

        if JSON_MODULE == "msgspec":
            order = "sorted" if sort_keys else "deterministic"
            self._encoder = Encoder(enc_hook=self._default_serializer, order=order)  # pyright: ignore[reportPossiblyUnboundVariable]
        elif JSON_MODULE == "orjson":
            self._orjson_option = orjson.OPT_SORT_KEYS if sort_keys else 0  # pyright: ignore[reportPossiblyUnboundVariable]

    @staticmethod
    def _default_serializer(obj: Any) -> Any:  # noqa: ANN401
        if isinstance(obj, dict):
            return obj
        if isinstance(obj, (datetime, date, time)):
            return obj.isoformat()
        if isinstance(obj, (list, tuple, set, frozenset)):
            return list(obj)
        return str(obj)

    def format(self, record: Record) -> str:
        data = {}
        for f in fields(record):
            value = getattr(record, f.name)
            data[f.name] = value
        data["message"] = record.message

        for old, new in self.rename.items():
            if old in data:
                data[new] = data.pop(old)

        if self.exclude:
            data = {
                key: value for key, value in data.items() if key not in self.exclude
            }

        if self.include:
            data = {key: value for key, value in data.items() if key in self.include}

        data = {key: value for key, value in data.items() if not key.startswith("_")}

        if JSON_MODULE == "orjson":
            return orjson.dumps(  # pyright: ignore[reportPossiblyUnboundVariable]
                data, default=self._default_serializer, option=self._orjson_option
            ).decode("utf-8")
        if JSON_MODULE == "msgspec":
            return self._encoder.encode(data).decode("utf-8")
        return dumps(  # pyright: ignore[reportPossiblyUnboundVariable]
            data,
            ensure_ascii=False,
            default=self._default_serializer,
            sort_keys=self.sort_keys,
        )
