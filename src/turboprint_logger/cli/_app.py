from __future__ import annotations

from rich.console import Console
from typer import Exit, Typer

from turboprint_logger import __version__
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

app.add_typer(commands.levels.app, name="levels")


@app.command(name="version", help="вывести версию")
def version() -> None:
    console.print(f"TurboPrint-Logger version: [bold]{__version__}[/bold]")


@app.callback(invoke_without_command=False)
def main() -> None:
    Exit(0)
