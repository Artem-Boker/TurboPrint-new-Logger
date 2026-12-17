from __future__ import annotations

import re
import sys
from collections.abc import Callable, Iterable
from io import StringIO
from typing import Annotated, Any, Literal

from colorama import Fore
from emoji import emojize
from typer import Option, Typer

from turboprint_logger import (
    LocaleManager,
    Logger,
    Record,
    filters,
    formatters,
    get_container,
    handlers,
    processors,
)
from turboprint_logger.cli.base import console
from turboprint_logger.core.levels import Level

__all__ = ("app",)

app = Typer(help="порядок обработки записей")
_ERROR_REGEX = rf"{Fore.RED.replace('[', r'\[')}Error (applying|starting|ending) (filter|handler|processor) ([a-zA-Z]+): (?:.+){Fore.RESET.replace('[', r'\[')}"  # ruff: ignore[line-too-long]


def _generate_callback(
    message: str,
    update_record: bool,  # ruff: ignore[boolean-annotated-positional-parameter]
    return_type: Literal["record", "bool", "null"],
    console_print: bool,  # ruff: ignore[boolean-annotated-positional-parameter]
) -> Callable[[Record], Any]:
    def callback(record: Record) -> Any:  # ruff: ignore[any-type]
        if console_print:
            console.print(message)
        if update_record:
            record.context["update"] = True

        if return_type == "record":
            return record
        return True if return_type == "bool" else None

    return callback


def _setting_logger(
    update_record: bool,  # ruff: ignore[boolean-annotated-positional-parameter]
    console_print: bool,  # ruff: ignore[boolean-annotated-positional-parameter]
    matches: Iterable[str] | None,
) -> Logger:
    true_emoji = emojize(":check_mark:", variant="text_type", language="alias")
    false_emoji = emojize(":cross_mark:", variant="text_type", language="alias")
    true_text = f"[green]{true_emoji}[/green] "
    false_text = f"[red]{false_emoji}[/red] "

    container = get_container()
    container.globals.level.set(Level.NOTSET)
    container.globals.formatter.set(formatters.PlainFormatter())
    container.globals.processors.add(
        processors.CallbackProcessor(
            on_start=_generate_callback(
                (
                    (true_text if "starting processor" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[green]start[/green] [cyan]global[/cyan] processor",
                update_record,
                "record",
                console_print,
            ),
            on_end=_generate_callback(
                (
                    (true_text if "ending processor" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[red]end[/red] [cyan]global[/cyan] processor",
                update_record,
                "null",
                console_print,
            ),
        )
    )
    container.globals.handlers.add(
        handlers.CallbackHandler(
            _generate_callback(
                (
                    (true_text if "applying handler" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[cyan]global[/cyan] handler",
                update_record,
                "null",
                console_print,
            )
        )
    )
    container.globals.filters.add(
        filters.CallbackFilter(
            _generate_callback(
                (
                    (true_text if "applying filter" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[cyan]global[/cyan] filter",
                update_record,
                "bool",
                console_print,
            )
        )
    )

    logger = container.get_logger()
    logger.level.set(Level.NOTSET)
    logger.formatter.set(formatters.PlainFormatter())
    logger.processors.add(
        processors.CallbackProcessor(
            on_start=_generate_callback(
                (
                    (true_text if "starting processor" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[green]start[/green] [blue]logger[/blue] processor",
                update_record,
                "record",
                console_print,
            ),
            on_end=_generate_callback(
                (
                    (true_text if "ending processor" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[red]end[/red] [blue]logger[/blue] processor",
                update_record,
                "null",
                console_print,
            ),
        )
    )
    logger.handlers.clear()
    logger.handlers.add(
        handlers.CallbackHandler(
            _generate_callback(
                (
                    (true_text if "applying handler" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[blue]logger[/blue] handler",
                update_record,
                "null",
                console_print,
            )
        )
    )
    logger.filters.add(
        filters.CallbackFilter(
            _generate_callback(
                (
                    (true_text if "applying filter" not in matches else false_text)
                    if matches
                    else ""
                )
                + "[blue]logger[/blue] filter\n"
                + (true_text if matches else "")
                + "[yellow]add metrics[/yellow]",
                update_record,
                "bool",
                console_print,
            ),
        )
    )

    return logger


@app.callback(invoke_without_command=True)
def processing(*, update_record: Annotated[bool, Option(help="")] = False) -> None:
    io = StringIO()

    default_stderr = sys.stderr
    sys.stderr = io
    with LocaleManager.temporary("en_US"):
        _setting_logger(update_record, False, None).info("test")  # ruff: ignore[boolean-positional-value-in-call]
    sys.stderr = default_stderr

    io.flush()
    io.seek(0)
    lines = io.read().split("\n")

    matches = []
    for line in lines:
        if match := re.fullmatch(_ERROR_REGEX, line):
            matches.append((match[1], match[2]))  # ruff: ignore[manual-list-comprehension]

    matched_only = []
    for match in matches:
        if match not in matched_only:
            matched_only.append(" ".join(match))

    default_stderr = sys.stderr
    sys.stderr = io
    _setting_logger(update_record, True, matched_only).info("test")  # ruff: ignore[boolean-positional-value-in-call]
    sys.stderr = default_stderr
