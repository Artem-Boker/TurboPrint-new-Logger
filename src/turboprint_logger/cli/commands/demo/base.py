from __future__ import annotations

from typer import Typer

from turboprint_logger.cli.base import register_commands
from turboprint_logger.cli.commands import demo

__all__ = ("app",)

app = Typer(name="demo", help="демонстарция работы", no_args_is_help=True)
register_commands(demo, app)
