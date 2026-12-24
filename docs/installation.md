# Установка

Нужен Python **3.12+**.

```bash
pip install TurboPrint-logger
# или
uv add TurboPrint-logger
```

## Extra `cli`

Добавляет `rich` и `typer` для [командной строки](cli.md):

```bash
pip install "TurboPrint-logger[cli]"
```

## Необязательные пакеты

Отдельных extra для них нет, ставьте вручную.

| Пакет                        | Для чего                            | Без него                    |
| ---------------------------- | ----------------------------------- | --------------------------- |
| `PyYAML`                     | YAML-конфиги и `YAMLFormatter`      | исключение при обращении    |
| `cachetools`                 | `DeduplicationFilter`               | `LibraryImportError`        |
| `orjson`, `msgspec`, `ujson` | более быстрый `JSONFormatter`       | стандартный `json`          |

Если установлено несколько JSON-библиотек, порядок выбора такой: `orjson`,
`msgspec`, `ujson`.

## Проверка

```python
from turboprint_logger import __version__, get_logger

print(__version__)          # 0.4.1
get_logger("app").info("работает")
```
