from __future__ import annotations

from pathlib import Path
from typing import Annotated, Literal

from rich.console import Console
from typer import Argument, Option, Typer

__all__ = ("app", "generate")
type _PROFILES = Literal["default", "minimal", "base", "full"]

app = Typer(help="генерация конфигурации")
console = Console()


@app.callback(invoke_without_command=True)
def generate(
    *,
    file: Annotated[Path, Argument(help="путь к файлу конфигурации")],
    profile: Annotated[_PROFILES, Option(help="профиль конфигурации")] = "default",
) -> None:
    console.print(file, profile)
    console.print("to be continued...")
