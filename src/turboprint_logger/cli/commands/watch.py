from __future__ import annotations

import re
from importlib.metadata import PackageNotFoundError, requires, version
from typing import Annotated

from rich.tree import Tree
from typer import Exit, Option, Typer

from turboprint_logger.cli.base import console
from turboprint_logger.utils.imports import OPTIONAL
from turboprint_logger.utils.std import write_error

__all__ = ("app",)

app = Typer(help="дерево зависимостей")

_PACKAGE = "TurboPrint-logger"
_NAME = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
_EXTRA = re.compile(r"""extra\s*==\s*['"]([^'"]+)['"]""")
_RENAME = {"yaml": "pyyaml"}


def _installed_version(name: str) -> str | None:
    try:
        return version(_RENAME.get(name, name))
    except PackageNotFoundError:
        return None


def _parse(requirement: str) -> tuple[str, str | None, bool]:
    """Вернуть имя, extra и признак прочих маркеров окружения."""
    spec, _, marker = requirement.partition(";")
    match = _NAME.match(spec)
    name = match.group(1) if match else spec.strip()
    extra = _EXTRA.search(marker)
    conditional = bool(_EXTRA.sub("", marker).strip(" ()and"))
    return name, extra.group(1) if extra else None, conditional


def _label(name: str) -> str:
    installed = _installed_version(name)
    if installed is None:
        return f"{name} [red]не установлен[/red]"
    return f"{name} [cyan]{installed}[/cyan]"


def _add(node: Tree, name: str, depth: int, path: frozenset[str]) -> None:
    """Рекурсивно добавить пакет и зависимости."""
    child = node.add(_label(name))
    key = re.sub(r"[-_.]+", "-", name).lower()
    if depth <= 1 or key in path or _installed_version(name) is None:
        return
    for requirement in requires(name) or ():
        dependency, extra, conditional = _parse(requirement)
        if extra or (conditional and _installed_version(dependency) is None):
            continue
        _add(child, dependency, depth - 1, path | {key})


@app.callback(invoke_without_command=True)
def watch(
    *,
    depth: Annotated[int, Option(min=1, help="глубина дерева")] = 1,
    show_all: Annotated[
        bool, Option("--all", help="показать extras и необязательные пакеты")
    ] = False,
) -> None:
    try:
        requirements = requires(_PACKAGE) or []
    except PackageNotFoundError:
        write_error("cli.package_not_installed", package_name=_PACKAGE)
        raise Exit(code=1) from None

    tree = Tree(f"[bold green]{_label(_PACKAGE)}[/bold green]")
    extras: dict[str, list[str]] = {}
    for requirement in requirements:
        name, extra, conditional = _parse(requirement)
        if extra:
            extras.setdefault(extra, []).append(name)
        elif not conditional or _installed_version(name) is not None:
            _add(tree, name, depth, frozenset())

    if show_all:
        for extra, names in extras.items():
            branch = tree.add(f"[yellow]extra: {extra}[/yellow]")
            for name in names:
                _add(branch, name, depth, frozenset())
        optional = tree.add("[yellow]необязательные[/yellow]")
        for module in sorted(OPTIONAL):
            _add(optional, module, depth, frozenset())

    console.print(tree)
