"""Configuration tests (code, JSON, YAML)."""

from __future__ import annotations

import io
import json

import pytest

from turboprint_logger import get_logger
from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler
from turboprint_logger.managers.config import ConfigManager


def test_config_via_code() -> None:
    buf = io.StringIO()
    cfg = Config(
        level=Level.DEBUG,
        handlers=[StreamHandler(buf)],
        formatter=SimpleFormatter("${message}"),
    )
    log = get_logger(f"cfg-code-{id(buf)}", config=cfg)
    log.debug("via-config")
    log.info("info-via-config")
    out = buf.getvalue()
    assert "via-config" in out
    assert "info-via-config" in out


def test_config_via_json(tmp_path_factory) -> None:
    from turboprint_logger import get_logger
    from turboprint_logger.core.levels import Level

    d = tmp_path_factory()
    name = f"json-cfg-{id(d)}"
    js = d / "logging.json"
    js.write_text(
        json.dumps({"loggers": {name: {"level": "WARNING"}}}),
        encoding="utf-8",
    )
    cfg = ConfigManager()
    cfg.apply(cfg.parse_file(js))
    log = get_logger(name)
    assert log.level.get().value == Level.WARNING.value


def test_config_via_yaml(tmp_path_factory) -> None:
    try:
        import yaml  # noqa: F401
    except ImportError:
        pytest.skip("PyYAML not installed")

    from turboprint_logger import get_logger
    from turboprint_logger.core.levels import Level

    d = tmp_path_factory()
    name = f"yaml-cfg-{id(d)}"
    yml = d / "logging.yaml"
    yml.write_text(f"loggers:\n  {name}:\n    level: INFO\n", encoding="utf-8")
    cfg = ConfigManager()
    cfg.apply(cfg.parse_file(yml))
    log = get_logger(name)
    assert log.level.get().value == Level.INFO.value


def test_config_manager_merge(tmp_path_factory) -> None:
    from turboprint_logger.core.levels import Level

    d = tmp_path_factory()
    name = f"merge-cfg-{id(d)}"
    js = d / "logging.json"
    js.write_text(
        json.dumps({"loggers": {name: {"level": "DEBUG"}}}),
        encoding="utf-8",
    )
    cfg = ConfigManager()
    cfg.apply(cfg.parse_file(js), merge=False)
    log = get_logger(name)
    assert log.level.get().value == Level.DEBUG.value
