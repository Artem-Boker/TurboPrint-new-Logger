from __future__ import annotations

import contextlib
from collections.abc import Callable
from json import loads as json_loads
from os import environ as env
from pathlib import Path
from re import Match as re_Match
from re import compile as re_compile
from threading import Event, RLock, Thread
from time import sleep
from typing import TYPE_CHECKING, Any, Protocol, cast

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.plugins import (
    get_filter,
    get_formatter,
    get_handler,
    get_processor,
)
from turboprint_logger.exceptions.managers import (
    ConfigParserError,
    ConfigReloadError,
    ConfigSpecError,
    ConfigWatchAlreadyRunningError,
)
from turboprint_logger.interfaces import Filter, Formatter, Handler
from turboprint_logger.interfaces.processor import Processor
from turboprint_logger.translate import t
from turboprint_logger.utils.imports import try_import
from turboprint_logger.utils.std import write_error

if TYPE_CHECKING:
    from turboprint_logger.core.container import Container
    from turboprint_logger.core.logger import Logger

__all__ = ("ConfigManager",)

_ROOT_LOGGER_NAME = "root"
_MAX_CONFIG_BYTES = 10 * 1024 * 1024
_ENV_PATTERN = re_compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]*))?\}")
_EXACT_ENV_PATTERN = re_compile(r"^\$\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]*))?\}$")


class ParserFunc(Protocol):
    def __call__(self, source: str) -> dict[str, Any]: ...


type ComponentFactory = Callable[[dict[str, Any]], object]


class ConfigManager:
    __slots__ = (
        "_container",
        "_factories",
        "_last_loaded",
        "_lock",
        "_parsers",
        "_stop_event",
        "_watch_file",
        "_watch_interval",
        "_watch_thread",
    )

    def __init__(self, container: Container | None = None) -> None:
        from turboprint_logger.core.container import (  # ruff: ignore[import-outside-top-level]
            get_default_container,
        )

        self._container = container or get_default_container()
        self._lock = RLock()
        self._parsers: dict[str, ParserFunc] = {}
        self._factories: dict[str, ComponentFactory] = {}
        self._last_loaded: dict[str, Any] | None = None
        self._watch_file: Path | None = None
        self._watch_interval = 1.0
        self._watch_thread: Thread | None = None
        self._stop_event = Event()
        self.register_parser("json", self._parse_json)
        self.register_parser("yaml", self._parse_yaml)
        self.register_parser("yml", self._parse_yaml)
        self._register_default_factories()

    def register_parser(self, extension: str, parser: ParserFunc) -> None:
        key = extension.strip().lower().removeprefix(".")
        with self._lock:
            self._parsers[key] = parser

    def register_factory(self, name: str, factory: ComponentFactory) -> None:
        key = name.strip().lower()
        with self._lock:
            self._factories[key] = factory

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
        return self._interpolate_value(data)

    def load_file(
        self, file_path: str | Path, *, merge: bool = False
    ) -> dict[str, Any]:
        config = self.parse_file(file_path)
        self.apply(config, merge=merge)
        with self._lock:
            self._last_loaded = config
        return config

    def apply(self, config: dict[str, Any], *, merge: bool = False) -> None:
        from turboprint_logger.core.logger import Logger  # ruff: ignore[import-outside-top-level]

        loggers = cast(dict[str, Any], config.get("loggers", {}))
        if not isinstance(loggers, dict):
            msg = t("config.loggers_not_dict")
            raise ConfigSpecError(msg)
        for name, raw_spec in loggers.items():
            if not isinstance(name, str):
                msg = t("config.logger_name_not_string", type_name=type(name).__name__)
                raise ConfigSpecError(msg)
            if not isinstance(raw_spec, dict):
                msg = t("config.logger_config_not_dict", name=name)
                raise ConfigSpecError(msg)
            logger_name = _ROOT_LOGGER_NAME if name == _ROOT_LOGGER_NAME else name

            logger = Logger.get_logger(logger_name, container=self._container)
            self._apply_logger(logger, raw_spec, merge=merge)

    def enable_auto_reload(
        self,
        file_path: str | Path,
        *,
        interval: float = 1.0,
        load_initial: bool = True,
    ) -> None:
        path = Path(file_path)
        if interval <= 0:
            msg = t("config.reload_interval_invalid")
            raise ConfigReloadError(msg)

        thread = self._create_thread(path, interval)
        if load_initial:
            try:
                self.load_file(path)
            except Exception:
                with self._lock:
                    self._watch_file = None
                    self._watch_thread = None
                    self._stop_event.set()
                raise

        if thread:
            thread.start()

    def _create_thread(self, path: Path, interval: float) -> Thread:
        with self._lock:
            if self._watch_thread and self._watch_thread.is_alive():
                msg = t("config.reload_already_enabled")
                raise ConfigWatchAlreadyRunningError(msg)
            self._watch_file = path
            self._watch_interval = interval
            self._stop_event.clear()
            self._watch_thread = Thread(target=self._watch_loop, daemon=True)
        return self._watch_thread

    def disable_auto_reload(self, *, timeout: float = 2.0) -> None:
        with self._lock:
            thread = self._watch_thread
            self._watch_thread = None
            self._watch_file = None
            self._stop_event.set()
        if thread:
            thread.join(timeout=timeout)

    def is_auto_reload_enabled(self) -> bool:
        with self._lock:
            return bool(self._watch_thread and self._watch_thread.is_alive())

    def _watch_loop(self) -> None:
        last_signature: tuple[int, int] | None = None
        while not self._stop_event.is_set():
            with self._lock:
                path = self._watch_file
                interval = self._watch_interval
            if path is None:
                return

            try:
                stat = path.stat()
                signature = (int(stat.st_mtime_ns), stat.st_size)
            except OSError:
                sleep(interval)
                continue

            if last_signature is None:
                last_signature = signature
            elif signature != last_signature:
                try:
                    self.load_file(path)
                except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
                    write_error(
                        "config.reload_failed",
                        exc_name=exc.__class__.__name__,
                        class_name=self.__class__.__name__,
                        path=path,
                        exc=exc,
                    )
                else:
                    last_signature = signature
            sleep(interval)

    def _register_default_factories(self) -> None:
        self.register_factory("formatter", self._build_formatter)
        self.register_factory("filter", self._build_filter)
        self.register_factory("handler", self._build_handler)
        self.register_factory("processor", self._build_processor)

    def _apply_logger(  # ruff: ignore[complex-structure, too-many-branches, too-many-statements]
        self, logger: Logger, spec: dict[str, Any], *, merge: bool = False
    ) -> None:
        if not merge:
            if "handlers" in spec:
                logger.handlers.clear()
            if "filters" in spec:
                logger.filters.clear()
            if "processors" in spec:
                logger.processors.clear()
            if "context" in spec:
                logger.context.clear()
            if "tags" in spec:
                logger.tags.clear()
            if "flags" in spec:
                logger.flags.clear()

        if "level" in spec:
            logger.level.set(self._as_level(spec["level"]))

        if "formatter" in spec:
            formatter = cast(
                Formatter, self._build_component("formatter", spec["formatter"])
            )
            logger.formatter.set(formatter)

        if "handlers" in spec:
            handlers_spec = spec["handlers"]
            if not isinstance(handlers_spec, list):
                msg = t("config.logger_key_type", key="handlers", type_name="list")
                raise ConfigSpecError(msg)
            handlers = [
                cast(Handler, self._build_component("handler", item))
                for item in handlers_spec
            ]
            logger.handlers.add(*handlers)
        if "processors" in spec:
            processors_spec = spec["processors"]
            if not isinstance(processors_spec, list):
                msg = t("config.logger_key_type", key="processors", type_name="list")
                raise ConfigSpecError(msg)
            processors = [
                cast(Processor, self._build_component("processor", item))
                for item in processors_spec
            ]
            logger.processors.add(*processors)
        if "filters" in spec:
            filters_spec = spec["filters"]
            if not isinstance(filters_spec, list):
                msg = t("config.logger_key_type", key="filters", type_name="list")
                raise ConfigSpecError(msg)
            filters = [
                cast("Filter", self._build_component("filter", item))
                for item in filters_spec
            ]
            logger.filters.add(*filters)
        if "propagate" in spec:
            logger._logger_state.propagate = bool(spec["propagate"])

        if "status" in spec:
            logger.status.logger.set(bool(spec["status"]))

        if "context" in spec:
            context = spec["context"]
            if not isinstance(context, dict):
                msg = t("config.logger_key_type", key="context", type_name="dict")
                raise ConfigSpecError(msg)
            logger.context.update(**context)
        if "tags" in spec:
            tags = spec["tags"]
            if not isinstance(tags, list):
                msg = t("config.logger_key_type", key="tags", type_name="list")
                raise ConfigSpecError(msg)
            logger.tags.add(*[str(tag) for tag in tags])
        if "flags" in spec:
            flags = spec["flags"]
            if not isinstance(flags, dict):
                msg = t("config.logger_key_type", key="flags", type_name="dict")
                raise ConfigSpecError(msg)
            logger.flags.update(**{
                str(key): bool(value) for key, value in flags.items()
            })

    def _build_component(self, kind: str, spec: str | dict[str, Any]) -> object:
        with self._lock:
            factory = self._factories.get(kind)
        if not factory:
            msg = t("config.unknown_kind", kind=kind)
            raise ConfigSpecError(msg)

        normalized_spec: dict[str, Any]
        if isinstance(spec, str):
            normalized_spec = {"name": spec}
        elif isinstance(spec, dict):
            normalized_spec = dict(spec)
        else:
            msg = t("config.invalid_spec", kind=kind, spec=repr(spec))
            raise ConfigSpecError(msg)

        return factory(normalized_spec)

    @staticmethod
    def _parse_json(source: str) -> dict[str, Any]:
        payload = json_loads(source)
        if not isinstance(payload, dict):
            msg = t("config.json_root_not_object")
            raise ConfigParserError(msg)
        return payload

    @staticmethod
    def _parse_yaml(source: str) -> dict[str, Any]:
        if not (safe_load := try_import("yaml", "safe_load")):
            msg = t("config.yaml_unavailable")
            raise ConfigParserError(msg)
        payload = safe_load(source)
        if payload is None:
            return {}
        if not isinstance(payload, dict):
            msg = t("config.yaml_root_not_object")
            raise ConfigParserError(msg)
        return payload

    @staticmethod
    def _as_level(value: object) -> LevelType:
        if isinstance(value, LevelType):
            return value
        if isinstance(value, str) and (level := Level.get_by_name(value)):
            return level
        msg = t("levels.unknown", value=repr(value))
        raise ConfigSpecError(msg)

    @staticmethod
    def _build_formatter(spec: dict[str, Any]) -> Formatter:
        name = str(spec.get("name", "")).strip()
        kwargs = spec.get("kwargs", {})
        if not name:
            msg = t("config.name_required", kind="Formatter")
            raise ConfigSpecError(msg)
        if not isinstance(kwargs, dict):
            msg = t("config.kwargs_not_dict", kind="Formatter")
            raise ConfigSpecError(msg)
        try:
            cls = get_formatter(name)
            return cls(**kwargs)
        except Exception as exc:
            msg = t("config.build_failed", kind="formatter", name=name, exc=exc)
            raise ConfigSpecError(msg) from exc

    def _build_filter(self, spec: dict[str, Any]) -> Filter:
        name = str(spec.get("name", "")).strip()
        kwargs = spec.get("kwargs", {})
        if not name:
            msg = t("config.name_required", kind="Filter")
            raise ConfigSpecError(msg)
        if not isinstance(kwargs, dict):
            msg = t("config.kwargs_not_dict", kind="Filter")
            raise ConfigSpecError(msg)

        kwargs = dict(kwargs)
        if "min_level" in kwargs:
            kwargs["min_level"] = self._as_level(kwargs["min_level"])
        if "max_level" in kwargs:
            kwargs["max_level"] = self._as_level(kwargs["max_level"])
        if "allowed_levels" in kwargs and isinstance(kwargs["allowed_levels"], list):
            kwargs["allowed_levels"] = [
                self._as_level(item) for item in kwargs["allowed_levels"]
            ]

        try:
            cls = get_filter(name)
            return cls(**kwargs)
        except Exception as exc:
            msg = t("config.build_failed", kind="filter", name=name, exc=exc)
            raise ConfigSpecError(msg) from exc

    @staticmethod
    def _build_processor(spec: dict[str, Any]) -> Processor:
        name = str(spec.get("name", "")).strip()
        kwargs = spec.get("kwargs", {})
        if not name:
            msg = t("config.name_required", kind="Processor")
            raise ConfigSpecError(msg)
        if not isinstance(kwargs, dict):
            msg = t("config.kwargs_not_dict", kind="Processor")
            raise ConfigSpecError(msg)

        try:
            cls = get_processor(name)
            return cls(**kwargs)
        except Exception as exc:
            msg = t("config.build_failed", kind="processor", name=name, exc=exc)
            raise ConfigSpecError(msg) from exc

    def _build_handler(self, spec: dict[str, Any]) -> Handler:
        name = str(spec.get("name", "")).strip()
        kwargs = spec.get("kwargs", {})
        if not name:
            msg = t("config.name_required", kind="Handler")
            raise ConfigSpecError(msg)
        if not isinstance(kwargs, dict):
            msg = t("config.kwargs_not_dict", kind="Handler")
            raise ConfigSpecError(msg)

        kwargs = dict(kwargs)
        if "level" in kwargs:
            kwargs["level"] = self._as_level(kwargs["level"])
        if "formatter" in kwargs:
            kwargs["formatter"] = self._build_component(
                "formatter", kwargs["formatter"]
            )
        if "filters" in kwargs:
            if not isinstance(kwargs["filters"], list):
                msg = t("config.handler_filters_not_list")
                raise ConfigSpecError(msg)
            kwargs["filters"] = [
                self._build_component("filter", filter_spec)
                for filter_spec in kwargs["filters"]
            ]

        try:
            cls = get_handler(name)
            return cls(**kwargs)
        except Exception as exc:
            msg = t("config.build_failed", kind="handler", name=name, exc=exc)
            raise ConfigSpecError(msg) from exc

    @staticmethod
    def _coerce_env_value(raw: str) -> Any:  # ruff: ignore[any-type]
        lowered = raw.strip().lower()
        if lowered in {"true", "false"}:
            return lowered == "true"
        with contextlib.suppress(ValueError):
            return int(raw)
        with contextlib.suppress(ValueError):
            return float(raw)
        return raw

    @classmethod
    def _resolve_token(cls, var_name: str, default: str | None) -> str:
        env_val = env.get(var_name)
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
