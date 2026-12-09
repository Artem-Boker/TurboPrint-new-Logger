from __future__ import annotations

from types import ModuleType

from rich.console import Console
from typer import Typer

__all__ = ("console", "not_ready", "register_commands")

console = Console()


def register_commands(commands_package: ModuleType, app: Typer) -> None:
    for command_name in commands_package.__all__:
        command_lib = getattr(commands_package, command_name)
        if command_lib and isinstance(command_lib.app, Typer):
            app.add_typer(command_lib.app, name=command_name)


def not_ready(app: Typer) -> None:
    @app.callback(invoke_without_command=True)
    def watch() -> None:
        console.print("[bold blue]to be continued...[/bold blue]")
