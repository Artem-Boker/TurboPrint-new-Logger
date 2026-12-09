from __future__ import annotations

from typer import Typer

from turboprint_logger.cli.base import not_ready

__all__ = ("app",)

app = Typer(help="подключенные плагины")
not_ready(app)
