# Установка

## Требования

- Python **3.14+**
- ОС: Windows, Linux, macOS

## Установка из PyPI

```bash
pip install TurboPrint-logger
# или
uv add TurboPrint-logger
```

## Дополнительные зависимости (extras)

| Extra    | Что добавляет                                          |
| -------- | ------------------------------------------------------ |
| `cli`    | `rich`, `typer` — CLI-утилита `turboprint`             |
| `json`   | `orjson`, `msgspec`, `ujson` — быстрый `JSONFormatter` |
| `config` | `pyyaml` — чтение `.yaml` / `.yml` конфигов            |
| `all`    | всё перечисленное                                      |

```bash
pip install "TurboPrint-logger[all]"
```

Без extras `JSONFormatter` работает на стандартном `json`, а CLI недоступен
(импорт `turboprint_logger.cli` поднимает `LibraryImportError`).

## Проверка установки

```python
from turboprint_logger import __version__, get_logger

print(__version__)            # 0.4.1
get_logger("app").info("работает")
```

Или через CLI:

```bash
turboprint version
tp version        # короткий алиас
```

## Установка для разработки

Проект собирается через [uv](https://docs.astral.sh/uv/) и управляется сессиями
[nox](https://nox.thea.codes/):

```bash
git clone https://github.com/Artem-Boker/TurboPrint-logger.git
cd TurboPrint-logger
uv sync --all-groups
```
