from __future__ import annotations

from rich.console import Console
from typer import Typer

from turboprint_logger.cli import commands

__all__ = ("app",)

app = Typer(
    name="turboprint_logger",
    help="TurboPrint logger CLI",
    no_args_is_help=True,
    rich_markup_mode="rich",
    pretty_exceptions_enable=True,
)
console = Console()


for command_name in commands.__all__:
    command_lib = getattr(commands, command_name)
    if command_lib and isinstance(command_lib.app, Typer):
        app.add_typer(command_lib.app, name=command_name)
