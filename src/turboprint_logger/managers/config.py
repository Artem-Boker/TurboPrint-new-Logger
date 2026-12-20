from __future__ import annotations

from collections.abc import Callable
from contextlib import suppress
from json import loads as json_loads
from os import environ
from pathlib import Path
from re import Match as re_Match
from re import compile as re_compile
from threading import Lock
from typing import TYPE_CHECKING, Any, Literal, overload

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.plugins import (
    get_filter,
    get_formatter,
    get_handler,
    get_processor,
)
from turboprint_logger.exceptions.managers import ConfigParserError, ConfigSpecError
from turboprint_logger.interfaces import Filter, Formatter, Handler, Processor
from turboprint_logger.translate import t
from turboprint_logger.utils.imports import try_import

if TYPE_CHECKING:
    from turboprint_logger.core.container import Container
    from turboprint_logger.core.logger import Logger


__all__ = ("ConfigManager",)
get_env = environ.get
type _ParserFunc = Callable[[str], dict[str, Any]]
_MAX_CONFIG_BYTES = 10 * 1024 * 1024  # 10 mb
_ENV_PATTERN = re_compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]*))?\}")
_EXACT_ENV_PATTERN = re_compile(r"^\$\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]*))?\}$")


def _as_level(value: object) -> LevelType:
    if isinstance(value, LevelType):
        return value
    if (isinstance(value, str) and (level := Level.get_by_name(value))) or (
        isinstance(value, int) and (level := Level.get_by_value(value))
    ):
        return level
    msg = t("levels.unknown", value=repr(value))
    raise ConfigSpecError(msg)


class _FileManager:
    _container: Container
    _parsers: dict[str, _ParserFunc]
    _lock: Lock

    def parse_file(self, file_path: str | Path) -> dict[str, Any]:
        path = Path(file_path).resolve()
        if not path.is_file():
            msg = t("config.file_not_found", path=path)
            raise ConfigParserError(msg)

        suffix = path.suffix.strip().lower().removeprefix(".")
        with self._lock:
            parser = self._parsers.get(suffix)
        if not parser:
            msg = t("config.unsupported_extension", suffix=path.suffix or "<none>")
            raise ConfigParserError(msg)

        try:
            size = path.stat().st_size
            if size > _MAX_CONFIG_BYTES:
                msg = t(
                    "config.file_too_large",
                    path=path,
                    size=size,
                    max_size=_MAX_CONFIG_BYTES,
                )
                raise ConfigParserError(msg)
            source = path.read_text(encoding="utf-8")
        except OSError as exc:
            msg = t("config.read_failed", path=path, exc=exc)
            raise ConfigParserError(msg) from exc
        except UnicodeDecodeError as exc:
            msg = t("config.not_utf8", path=path, exc=exc)
            raise ConfigParserError(msg) from exc

        try:
            data = parser(source)
        except ConfigParserError:
            raise
        except Exception as exc:
            msg = t("config.parse_failed", path=path, exc=exc)
            raise ConfigParserError(msg) from exc
        return _Environ._interpolate_value(data)

    def load_file(
        self, file_path: str | Path, *, merge: bool = False
    ) -> dict[str, Any]:
        config = self.parse_file(file_path)
        self.apply(config, merge=merge)
        return config

    def apply(self, config: dict[str, Any], *, merge: bool = False) -> None:
        from turboprint_logger.core.logger import Logger  # ruff: ignore[import-outside-top-level]

        loggers = config.get("loggers", {})
        if not isinstance(loggers, dict):
            msg = t("config.loggers_not_dict")
            raise ConfigSpecError(msg)

        for logger_name, raw_config in loggers.items():
            if not isinstance(logger_name, str):
                msg = t(
                    "config.logger_name_not_string",
                    type_name=type(logger_name).__name__,
                )
                raise ConfigSpecError(msg)
            if not isinstance(raw_config, dict):
                msg = t("config.logger_config_not_dict", name=logger_name)
                raise ConfigSpecError(msg)

            logger = Logger.get_logger(logger_name, container=self._container)
            self.apply_logger(logger, raw_config, merge=merge)

    def apply_logger(
        self, logger: Logger, config: dict[str, Any], *, merge: bool = False
    ) -> None:
        defaults = self._container.defaults

        if not merge:
            logger.clear()

        logger.level.set(_as_level(config.get("level", defaults.level.get())))
        logger.formatter.set(_Builder.build_element("formatter", **config["formatter"]))
        self._apply_interface(logger, config, "handlers")
        self._apply_interface(logger, config, "filters")
        self._apply_interface(logger, config, "processors")
        logger.propagate = bool(config.get("propagate", defaults.propagate))
        logger.status.logger.set(
            bool(config.get("status", defaults.status.logger.get()))
        )
        if "context" in config and not isinstance(config["context"], dict):
            msg = t("config.logger_element_config", key="context", type="dict")
            raise ConfigSpecError(msg)
        logger.context.update(**config.get("context", defaults.context.get()))
        if "tags" in config and not isinstance(config["tags"], list):
            msg = t("config.logger_element_config", key="tags", type="list")
            raise ConfigSpecError(msg)
        logger.tags.add(*config.get("tags", defaults.tags.get()))
        if "flags" in config and not isinstance(config["flags"], dict):
            msg = t("config.logger_element_config", key="flags", type="dict")
            raise ConfigSpecError(msg)
        logger.flags.update(**config.get("flags", defaults.flags.get()))

    @staticmethod
    def _apply_interface(
        logger: Logger,
        config: dict[str, Any],
        element: Literal["handlers", "filters", "processors"],
    ) -> None:
        if element in config and not isinstance(config[element], list):
            msg = t("config.logger_key_type", key=element, type_name="list")
            raise ConfigSpecError(msg)
        for handler_config in config[element]:
            if isinstance(handler_config, str):
                handler_config = {"name": handler_config.strip()}  # ruff: ignore[redefined-for-or-with-target]
            if not isinstance(handler_config, dict):
                msg = t("config.logger_interface_config", key=element)
                raise ConfigSpecError(msg)
        getattr(logger, element).add(*[
            _Builder.build_element(element[:-1], **handler_config)
            for handler_config in config[element]
        ])


class _Builder:
    @classmethod
    def _configure_kwargs(cls, kwargs: dict[str, Any]) -> dict[str, Any]:
        if "level" in kwargs:
            kwargs["level"] = _as_level(kwargs["level"])
        if "min_level" in kwargs:
            kwargs["min_level"] = _as_level(kwargs["min_level"])
        if "max_level" in kwargs:
            kwargs["max_level"] = _as_level(kwargs["max_level"])
        if "allowed_levels" in kwargs and isinstance(kwargs["allowed_levels"], list):
            kwargs["allowed_levels"] = [
                _as_level(item) for item in kwargs["allowed_levels"]
            ]
        if "formatter" in kwargs:
            kwargs["formatter"] = cls.build_element(kwargs["formatter"], "formatter")
        if "filters" in kwargs:
            if not isinstance(kwargs["filters"], list):
                msg = t("config.handler_filters_not_list")
                raise ConfigSpecError(msg)
            kwargs["filters"] = [
                cls.build_element(filter_spec, "filter")
                for filter_spec in kwargs["filters"]
            ]
        return kwargs

    @overload
    @classmethod
    def build_element(
        cls,
        element_type: Literal["formatter"],
        name: str = "",
        **kwargs,
    ) -> Formatter: ...

    @overload
    @classmethod
    def build_element(
        cls,
        element_type: Literal["filter"],
        name: str = "",
        **kwargs,
    ) -> Filter: ...

    @overload
    @classmethod
    def build_element(
        cls,
        element_type: Literal["handler"],
        name: str = "",
        **kwargs,
    ) -> Handler: ...

    @overload
    @classmethod
    def build_element(
        cls,
        element_type: Literal["processor"],
        name: str = "",
        **kwargs,
    ) -> Processor: ...

    @classmethod
    def build_element(
        cls,
        element_type: Literal["formatter", "filter", "handler", "processor"],
        name: str = "",
        **kwargs,
    ) -> Formatter | Filter | Handler | Processor:
        if not name:
            msg = t("config.name_required", kind=element_type.strip().capitalize())
            raise ConfigSpecError(msg)
        if not isinstance(kwargs, dict):
            msg = t("config.kwargs_not_dict", kind=element_type.strip().capitalize())
            raise ConfigSpecError(msg)

        kwargs = cls._configure_kwargs(kwargs)

        try:
            func = {
                "formatter": get_formatter,
                "filter": get_filter,
                "handler": get_handler,
                "processor": get_processor,
            }[element_type.strip().lower()]
            return func(name.strip())(**kwargs)
        except Exception as exc:
            msg = t(
                "config.build_failed",
                kind=element_type.strip().lower(),
                name=name.strip(),
                exc=exc,
            )
            raise ConfigSpecError(msg) from exc


class _Parser:
    @staticmethod
    def parse_json(source: str) -> dict[str, Any]:
        result = json_loads(source)
        if not isinstance(result, dict):
            msg = t("config.json_root_not_object")
            raise ConfigParserError(msg)
        return result

    @staticmethod
    def parse_yaml(source: str) -> dict[str, Any]:
        if not (safe_load := try_import("yaml", "safe_load")):
            msg = t("config.yaml_unavailable")
            raise ConfigParserError(msg)
        result = safe_load(source)
        if result is None:
            return {}
        if not isinstance(result, dict):
            msg = t("config.yaml_root_not_object")
            raise ConfigParserError(msg)
        return result


class _Environ:
    @staticmethod
    def _coerce_env_value(raw: str) -> Any:  # ruff: ignore[any-type]
        lowered = raw.strip().lower()
        if lowered in {"true", "false"}:
            return lowered == "true"
        with suppress(ValueError):
            return int(raw.strip())
        with suppress(ValueError):
            return float(raw.strip())
        return raw

    @classmethod
    def _resolve_token(cls, var_name: str, default: str | None) -> str:
        env_val = get_env(var_name)
        if env_val is not None:
            return env_val
        if default is not None:
            return default
        msg = t("config.env_not_set", var_name=var_name)
        raise ConfigSpecError(msg)

    @classmethod
    def _interpolate_str(cls, value: str) -> Any:  # ruff: ignore[any-type]
        if "$" not in value:
            return value

        exact = _EXACT_ENV_PATTERN.match(value)
        if exact:
            var_name, default = exact.group(1), exact.group(2)
            resolved = cls._resolve_token(var_name, default)
            return (
                cls._coerce_env_value(resolved)
                if isinstance(resolved, str)
                else resolved
            )

        def _replace(match: re_Match[str]) -> str:
            var_name, default = match.group(1), match.group(2)
            return str(cls._resolve_token(var_name, default))

        return _ENV_PATTERN.sub(_replace, value)

    @classmethod
    def _interpolate_value(cls, node: Any) -> Any:  # ruff: ignore[any-type]
        if isinstance(node, str):
            return cls._interpolate_str(node)
        if isinstance(node, list):
            return [cls._interpolate_value(item) for item in node]
        if isinstance(node, dict):
            return {k: cls._interpolate_value(v) for k, v in node.items()}
        return node


class ConfigManager(_FileManager):
    __slots__ = ("_container", "_lock", "_parsers")

    def __init__(self, container: Container | None = None) -> None:
        from turboprint_logger.core.container import get_default_container  # ruff: ignore[import-outside-top-level]

        self._container = container or get_default_container()
        self._parsers: dict[str, _ParserFunc] = {}
        self._lock = Lock()
        self._register_default_parsers()

    def _register_default_parsers(self) -> None:
        self.register_parser("json", _Parser.parse_json)
        self.register_parser("yaml", _Parser.parse_yaml)
        self.register_parser("yml", _Parser.parse_yaml)

    def register_parser(self, extension: str, parser: _ParserFunc) -> None:
        key = extension.strip().lower().removeprefix(".")
        with self._lock:
            self._parsers[key] = parser
