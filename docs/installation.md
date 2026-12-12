# Установка

Нужен Python **3.14+**.

```bash
pip install TurboPrint-logger
uv add TurboPrint-logger
```

## Extra

Extra один — `cli` (`rich`, `typer`):

```bash
pip install "TurboPrint-logger[cli]"
```

## Необязательные пакеты

Ставятся вручную, отдельных extra для них нет.

| Пакет                        | Для чего                                |
| ---------------------------- | --------------------------------------- |
| `PyYAML`                     | `.yaml`/`.yml`-конфиги, `YAMLFormatter` |
| `cachetools`                 | `DeduplicationFilter`                   |
| `orjson`, `msgspec`, `ujson` | ускорение `JSONFormatter`               |

## Проверка

```python
from turboprint_logger import __version__, get_logger

print(__version__)   # 0.4.1
get_logger("app").info("работает")
```
