"""Тесты контейнеров."""

from __future__ import annotations

from turboprint_logger import get_logger
from turboprint_logger.core.container import Container


def test_container_isolation(isolated_container) -> None:
    c1 = Container.get_container(f"iso-1-{id(isolated_container)}")
    c2 = Container.get_container(f"iso-2-{id(isolated_container)}")
    assert c1 is not c2
    log1 = get_logger("shared-name", container=c1)
    log2 = get_logger("shared-name", container=c2)
    assert log1 is not log2


def test_default_container_singleton() -> None:
    from turboprint_logger import get_default_container

    c1 = get_default_container()
    c2 = get_default_container()
    assert c1 is c2


def test_container_get_metrics(isolated_container) -> None:
    metrics = isolated_container.get_metrics()
    assert isinstance(metrics, dict)
