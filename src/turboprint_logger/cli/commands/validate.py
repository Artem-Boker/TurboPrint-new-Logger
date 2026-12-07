from __future__ import annotations

from pathlib import Path
from typing import Annotated

from rich.console import Console
from typer import Argument, Typer

__all__ = ("app", "validate")

app = Typer(help="валидация конфигурации")
console = Console()


@app.callback(invoke_without_command=True)
def validate(
    *, file: Annotated[Path, Argument(help="путь к файлу конфигурации")]
) -> None:
    console.print(file)
    console.print("to be continued...")
