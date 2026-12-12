# Быстрый старт

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)

log.debug("Отладка")
log.info("Сервер запущен", context={"port": 8000}, tags=["startup"])
log.log(Level.SUCCESS, "Миграция завершена")
```

Порог по умолчанию — `INFO`. Вывод идёт в `stdout`, время — в UTC:

```text
[2026-12-12 14:44:53.488007] app | INFO: Сервер запущен
```

## Аргументы методов

`debug`, `info`, `warning`, `error`, `critical` и `log(level, message)` принимают:

| Аргумент         | Тип               | Назначение                          |
| ---------------- | ----------------- | ----------------------------------- |
| `tags`           | `list[str]`       | теги записи                         |
| `flags`          | `dict[str, bool]` | флаги записи                        |
| `context`        | `dict[str, Any]`  | произвольные данные                 |
| `exception_info` | `tuple`           | результат `sys.exc_info()`          |

`exception()` пишет на уровне `ERROR` и берёт `exc_info()` сам. Методы возвращают
`Record` или `None`, если запись отброшена.

> Встроенный `SimpleFormatter` не выводит traceback. Чтобы увидеть исключение,
> используйте [свой форматтер](formatters.md#вывод-traceback).

## Запись в файл

```python
from turboprint_logger.formatters import JSONFormatter
from turboprint_logger.handlers import RotatingFileHandler

log.handlers.add(
    RotatingFileHandler(
        "logs/app.log",
        formatter=JSONFormatter(exclude=["frame"]),
        max_bytes=5_000_000,
        backup_count=5,
    )
)
log.flush()      # сбросить буферы
log.shutdown()   # закрыть обработчики и выключить логгер
```
