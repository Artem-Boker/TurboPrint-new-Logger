from __future__ import annotations

from typer import Typer

from turboprint_logger.cli.base import not_ready

__all__ = ("app",)

app = Typer(help="дерево зависимостей")
not_ready(app)
