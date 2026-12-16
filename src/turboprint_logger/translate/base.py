from __future__ import annotations

from json import loads
from pathlib import Path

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
        raise Exception("LanguageNotSupported")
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
        raise Exception("LanguageFileNotSupported")
    return file_translates


def t(key: str, locale: str = "en") -> str:
    return key
    keys = key.strip().split(".")
    locale = _format_locale(locale)
    if len(keys) != 2:  # ruff: ignore[magic-value-comparison]
        raise Exception("LanguageKeyNotSupported")
    filename = keys[0].strip().lower()
    supported_file_names = _get_translation_files(locale)
    if filename not in supported_file_names:
        raise Exception("LanguageKeyNotSupported")
    key = keys[1].strip().lower()
    file_translates = _get_file_translates(locale, filename)
    if key not in file_translates:
        raise Exception("LanguageKeyNotSupported")
    return file_translates[key]
