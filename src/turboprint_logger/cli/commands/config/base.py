from __future__ import annotations

from typer import Typer

from turboprint_logger.cli.base import register_commands
from turboprint_logger.cli.commands import config

__all__ = ("app",)

app = Typer(name="config", help="действия c конфигурацией", no_args_is_help=True)
register_commands(config, app)
