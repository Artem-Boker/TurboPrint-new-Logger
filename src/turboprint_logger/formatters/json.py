from __future__ import annotations

from turboprint_logger.core.record import Record
from turboprint_logger.formatters.structured import StructuredFormatter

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


class JSONFormatter(StructuredFormatter):
    def format(self, record: Record) -> str:
        data = self._build_dict(record)

        if JSON_MODULE == "orjson":
            return orjson.dumps(  # pyright: ignore[reportPossiblyUnboundVariable]
                data, default=self._default_serializer, option=0
            ).decode("utf-8")
        if JSON_MODULE == "msgspec":
            return (
                Encoder(enc_hook=self._default_serializer, order="deterministic")  # pyright: ignore[reportPossiblyUnboundVariable]
                .encode(data)
                .decode("utf-8")
            )
        return dumps(  # pyright: ignore[reportPossiblyUnboundVariable]
            data, ensure_ascii=False, default=self._default_serializer, sort_keys=False
        )
