"""Тесты уровней логирования."""

from __future__ import annotations

import contextlib

from turboprint_logger.core.levels import Level


def test_level_values() -> None:
    expected = {
        "NOTSET": 0,
        "TRACE": 10,
        "VERBOSE": 20,
        "DEBUG": 30,
        "LOG": 40,
        "INFO": 50,
        "NOTICE": 60,
        "SUCCESS": 70,
        "PERFORMANCE": 80,
        "EVENT": 90,
        "WARNING": 100,
        "SECURITY": 110,
        "ERROR": 120,
        "AUDIT": 130,
        "CRITICAL": 140,
        "ALERT": 150,
        "FATAL": 160,
        "EMERGENCY": 170,
    }
    for name, value in expected.items():
        lvl = Level.get_by_name(name)
        assert lvl is not None, f"missing level {name}"
        assert lvl.value == value, f"{name}: expected {value}, got {lvl.value}"


def test_level_ordering() -> None:
    assert Level.INFO.value < Level.WARNING.value
    assert Level.WARNING.value < Level.SECURITY.value < Level.ERROR.value
    assert Level.ERROR.value < Level.AUDIT.value < Level.CRITICAL.value


def test_level_passed_level() -> None:
    assert Level.DEBUG.passed_level(Level.INFO)
    assert Level.DEBUG.passed_level(Level.DEBUG)
    assert not Level.DEBUG.passed_level(Level.TRACE)
    assert Level.WARNING.passed_level(Level.SECURITY)


def test_custom_level_register_and_get() -> None:
    with contextlib.suppress(Exception):
        Level.register("CUSTOM_TEST", 999)
    lvl = Level.get_by_name("CUSTOM_TEST")
    assert lvl is not None
    assert lvl.value == 999
    assert Level.get_by_value(999) is lvl
