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
type _ElementType = Literal["formatter", "filter", "handler", "processor"]
_MAX_CONFIG_BYTES = 10 * 1024 * 1024  # 10 mb
_ENV_PATTERN = re_compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]*))?\}")
_EXACT_ENV_PATTERN = re_compile(r"^\$\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]*))?\}$")
_GETTERS: dict[str, Callable[[str], Any]] = {
    "formatter": get_formatter,
    "filter": get_filter,
    "handler": get_handler,
    "processor": get_processor,
}
_INTERFACES: dict[str, _ElementType] = {
    "handlers": "handler",
    "filters": "filter",
    "processors": "processor",
}
_COLLECTIONS: dict[str, tuple[type, Callable[[Any], Any]]] = {
    "context": (dict, lambda value: {str(k): v for k, v in value.items()}),
    "tags": (list, lambda value: [str(tag) for tag in value]),
    "flags": (dict, lambda value: {str(k): bool(v) for k, v in value.items()}),
}
_CLEARED_ON_REPLACE = (*_INTERFACES, *_COLLECTIONS)


def _as_level(value: object) -> LevelType:
    if isinstance(value, LevelType):
        return value
    if isinstance(value, bool):
        msg = t("levels.unknown", value=repr(value))
        raise ConfigSpecError(msg)
    if (isinstance(value, str) and (level := Level.get_by_name(value))) or (
        isinstance(value, int) and (level := Level.get_by_value(value))
    ):
        return level
    msg = t("levels.unknown", value=repr(value))
    raise ConfigSpecError(msg)


class _FileManager:
    __slots__ = ()

    _container: Container
    _parsers: dict[str, _ParserFunc]
    _lock: Lock

    def parse_file(self, file_path: str | Path) -> dict[str, Any]:
        path = Path(file_path).expanduser()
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
        if not isinstance(data, dict):
            msg = t("config.root_not_dict")
            raise ConfigSpecError(msg)
        return _Environ._interpolate_value(data)

    def load_file(
        self, file_path: str | Path, *, merge: bool = False
    ) -> dict[str, Any]:
        config = self.parse_file(file_path)
        self.apply(config, merge=merge)
        return config

    def apply(self, config: dict[str, Any], *, merge: bool = False) -> None:
        """Apply the config.

        Everything is validated and built first and only then are loggers
        changed, so an error in the config never leaves a logger half-applied.
        """
        from turboprint_logger.core.logger import Logger  # ruff: ignore[import-outside-top-level]

        if not isinstance(config, dict):
            msg = t("config.root_not_dict")
            raise ConfigSpecError(msg)
        loggers = config.get("loggers", {})
        if not isinstance(loggers, dict):
            msg = t("config.loggers_not_dict")
            raise ConfigSpecError(msg)

        plans: list[tuple[str, dict[str, Any]]] = []
        built_handlers: list[Handler] = []
        try:
            for logger_name, raw_config in loggers.items():
                self._check_logger_entry(logger_name, raw_config)
                plans.append((logger_name, self._plan(raw_config, built_handlers)))
        except BaseException:
            self._close_all(built_handlers)
            raise

        for logger_name, plan in plans:
            logger = Logger.get_logger(logger_name, container=self._container)
            self._commit(logger, plan, merge=merge)

    def apply_logger(
        self, logger: Logger, config: dict[str, Any], *, merge: bool = False
    ) -> None:
        built_handlers: list[Handler] = []
        try:
            plan = self._plan(config, built_handlers)
        except BaseException:
            self._close_all(built_handlers)
            raise
        self._commit(logger, plan, merge=merge)

    @staticmethod
    def _check_logger_entry(name: object, raw_config: object) -> None:
        if not isinstance(name, str):
            msg = t("config.logger_name_not_string", type_name=type(name).__name__)
            raise ConfigSpecError(msg)
        if not isinstance(raw_config, dict):
            msg = t("config.logger_config_not_dict", name=name)
            raise ConfigSpecError(msg)

    @staticmethod
    def _close_all(handlers: list[Handler]) -> None:
        for handler in handlers:
            with suppress(Exception):
                handler.close()

    @classmethod
    def _plan(
        cls, config: dict[str, Any], built_handlers: list[Handler]
    ) -> dict[str, Any]:
        """Validate and build values without touching the logger state.

        Only keys present in the config get into the plan: an omitted key
        changes nothing.
        """
        plan: dict[str, Any] = {}
        cls._plan_scalars(config, plan)
        cls._plan_interfaces(config, plan, built_handlers)
        cls._plan_collections(config, plan)
        return plan

    @staticmethod
    def _plan_scalars(config: dict[str, Any], plan: dict[str, Any]) -> None:
        if "level" in config:
            plan["level"] = _as_level(config["level"])
        if "formatter" in config:
            plan["formatter"] = _Builder.build_element("formatter", config["formatter"])
        for key in ("propagate", "status"):
            if key in config:
                plan[key] = bool(config[key])

    @staticmethod
    def _plan_interfaces(
        config: dict[str, Any], plan: dict[str, Any], built_handlers: list[Handler]
    ) -> None:
        for key, element_type in _INTERFACES.items():
            if key not in config:
                continue
            if not isinstance(config[key], list):
                msg = t("config.logger_key_type", key=key, type_name="list")
                raise ConfigSpecError(msg)
            elements: list[Any] = []
            for item in config[key]:
                element = _Builder.build_element(element_type, item)
                if element_type == "handler":
                    built_handlers.append(element)  # ty: ignore[invalid-argument-type]
                elements.append(element)
            plan[key] = elements

    @staticmethod
    def _plan_collections(config: dict[str, Any], plan: dict[str, Any]) -> None:
        for key, (expected, convert) in _COLLECTIONS.items():
            if key not in config:
                continue
            if not isinstance(config[key], expected):
                msg = t("config.logger_element_config", key=key, type=expected.__name__)
                raise ConfigSpecError(msg)
            plan[key] = convert(config[key])

    @classmethod
    def _commit(cls, logger: Logger, plan: dict[str, Any], *, merge: bool) -> None:
        if not merge:
            for key in _CLEARED_ON_REPLACE:
                if key in plan:
                    getattr(logger, key).clear()
        cls._commit_scalars(logger, plan)
        for key in (*_INTERFACES, "tags"):
            if plan.get(key):
                getattr(logger, key).add(*plan[key])
        for key in ("context", "flags"):
            if plan.get(key):
                getattr(logger, key).update(**plan[key])

    @staticmethod
    def _commit_scalars(logger: Logger, plan: dict[str, Any]) -> None:
        if "level" in plan:
            logger.level.set(plan["level"])
        if "formatter" in plan:
            logger.formatter.set(plan["formatter"])
        if "propagate" in plan:
            logger.propagate = plan["propagate"]
        if "status" in plan:
            logger.status.logger.set(plan["status"])


class _Builder:
    @staticmethod
    def _split_spec(
        element_type: _ElementType, spec: object
    ) -> tuple[str, dict[str, Any]]:
        """Spec is a name, `{name, kwargs}` or flat `{name, **kwargs}`."""
        kind = element_type.capitalize()
        if isinstance(spec, str):
            spec = {"name": spec}
        if not isinstance(spec, dict):
            msg = t("config.invalid_spec", kind=element_type, spec=repr(spec))
            raise ConfigSpecError(msg)
        name = str(spec.get("name", "")).strip()
        if not name:
            msg = t("config.name_required", kind=kind)
            raise ConfigSpecError(msg)
        kwargs = spec.get("kwargs", {})
        if not isinstance(kwargs, dict):
            msg = t("config.kwargs_not_dict", kind=kind)
            raise ConfigSpecError(msg)
        flat = {k: v for k, v in spec.items() if k not in {"name", "kwargs"}}
        return name, {**kwargs, **flat}  # a new dict: the source spec is never mutated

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
            kwargs["formatter"] = cls.build_element("formatter", kwargs["formatter"])
        if "filters" in kwargs:
            if not isinstance(kwargs["filters"], list):
                msg = t("config.handler_filters_not_list")
                raise ConfigSpecError(msg)
            kwargs["filters"] = [
                cls.build_element("filter", filter_spec)
                for filter_spec in kwargs["filters"]
            ]
        return kwargs

    @overload
    @classmethod
    def build_element(
        cls, element_type: Literal["formatter"], spec: str | dict[str, Any]
    ) -> Formatter: ...

    @overload
    @classmethod
    def build_element(
        cls, element_type: Literal["filter"], spec: str | dict[str, Any]
    ) -> Filter: ...

    @overload
    @classmethod
    def build_element(
        cls, element_type: Literal["handler"], spec: str | dict[str, Any]
    ) -> Handler: ...

    @overload
    @classmethod
    def build_element(
        cls, element_type: Literal["processor"], spec: str | dict[str, Any]
    ) -> Processor: ...

    @classmethod
    def build_element(
        cls, element_type: _ElementType, spec: str | dict[str, Any]
    ) -> Formatter | Filter | Handler | Processor:
        name, kwargs = cls._split_spec(element_type, spec)
        kwargs = cls._configure_kwargs(kwargs)
        try:
            return _GETTERS[element_type](name)(**kwargs)
        except Exception as exc:
            msg = t("config.build_failed", kind=element_type, name=name, exc=exc)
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
