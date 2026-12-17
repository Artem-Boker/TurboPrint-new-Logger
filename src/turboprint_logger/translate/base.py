from __future__ import annotations

from json import loads
from pathlib import Path
from string import Template

from turboprint_logger.exceptions.translate import (
    TranslateKeyError,
    TranslateLanguageError,
)

__all__ = ("t",)
_SUPPORTED_LOCALES = ("ru", "en")


def _format_locale(locale: str) -> str:
    locale = locale.split("_", maxsplit=1)[0].lower()
    if len(locale) >= 2:  # ruff: ignore[magic-value-comparison]
        locale = locale[:2]
    if locale not in _SUPPORTED_LOCALES:
        locale = "en"
    return locale


def _get_translation_files(locale: str) -> list[str]:
    translate_directory = Path(__file__).parent
    supported_locales = [
        el.name.strip().lower()
        for el in translate_directory.iterdir()
        if el.is_dir() and not el.name.strip().startswith("_")
    ]
    if locale not in supported_locales:
        msg = _own_error("locale_not_supported")
        raise TranslateLanguageError(msg)
    return [
        el.name.strip().removesuffix(".json").lower()
        for el in (translate_directory / locale).iterdir()
        if el.is_file()
        and not el.name.strip().startswith("_")
        and el.name.strip().endswith(".json")
    ]


def _get_file_translates(locale: str, file_name: str) -> dict[str, str]:
    translate_directory = Path(__file__).parent
    file_path = translate_directory / locale / f"{file_name}.json"
    file_translates = loads(file_path.read_bytes())
    if not isinstance(file_translates, dict):
        msg = _own_error("invalid_file_format")
        raise TranslateLanguageError(msg)
    return file_translates


def _current_locale() -> str:
    from turboprint_logger.managers.locale import LocaleManager  # ruff: ignore[import-outside-top-level]

    return LocaleManager.get()


def _own_error(key: str) -> str:
    directory = Path(__file__).parent / _format_locale(_current_locale())
    try:
        return loads((directory / "translate.json").read_bytes())[key]
    except (OSError, ValueError, KeyError, TypeError):
        return key


def t(key: str, locale: str | None = None, /, **kwargs: object) -> str:
    keys = key.strip().split(".")
    locale = _format_locale(locale or _current_locale())
    if len(keys) != 2:  # ruff: ignore[magic-value-comparison]
        msg = _own_error("invalid_key_format")
        raise TranslateKeyError(msg)
    filename = keys[0].strip().lower()
    supported_file_names = _get_translation_files(locale)
    if filename not in supported_file_names:
        msg = _own_error("file_not_supported")
        raise TranslateKeyError(msg)
    key = keys[1].strip().lower()
    file_translates = _get_file_translates(locale, filename)
    if key not in file_translates:
        msg = _own_error("key_not_found")
        raise TranslateKeyError(msg)
    translated = Template(file_translates[key])
    return translated.safe_substitute(kwargs)
