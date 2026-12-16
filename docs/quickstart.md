# Быстрый старт

## Первые сообщения

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)

log.debug("Отладка")
log.info("Сервер запущен", context={"port": 8000}, tags=["startup"])
log.log(Level.SUCCESS, "Миграция завершена")
```

Без настройки порог равен `INFO`, вывод цветной и идёт в `stdout`, время — в UTC:

```text
[2026-12-16 04:39:25.342090] app | INFO: Сервер запущен
```

Контекст и теги в стандартный шаблон не входят. Чтобы видеть их, задайте свой:

```python
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log.handlers.clear()
log.handlers.add(
    StreamHandler(
        formatter=SimpleFormatter("${level_name} ${message} ${context}", colored=True)
    )
)
```

## Аргументы методов

Есть `debug`, `info`, `warning`, `error`, `critical`, `exception` и
`log(level, message)`. Все, кроме сообщения и уровня, передаются по имени.

| Аргумент         | Тип               | Назначение                 |
| ---------------- | ----------------- | -------------------------- |
| `context`        | `dict[str, Any]`  | данные записи              |
| `tags`           | `list[str]`       | теги                       |
| `flags`          | `dict[str, bool]` | флаги                      |
| `exception_info` | `tuple`           | результат `sys.exc_info()` |

Метод возвращает [`Record`](record.md) или `None`, если запись не прошла уровень,
статус или фильтры.

## Исключения

```python
try:
    1 / 0
except ZeroDivisionError:
    log.exception("Расчёт не удался")
```

`exception()` пишет на уровне `ERROR` и сам берёт `sys.exc_info()`. Стандартный
шаблон **не печатает traceback** — возьмите
[форматтер с traceback](formatters.md#вывод-traceback).

## Запись в файл

```python
from turboprint_logger.formatters import JSONFormatter
from turboprint_logger.handlers import RotatingFileHandler

log.handlers.add(
    RotatingFileHandler(
        "logs/app.log",
        formatter=JSONFormatter(exclude=["frame"]),
        max_bytes=5_000_000,
        backup_count=5,          # без этого ротация удаляет файл
    )
)
log.info("попадёт в файл")
log.flush()                      # сбросить буферы
log.shutdown()                   # закрыть обработчики и выключить логгер
```

## Что дальше

[Логгеры](loggers.md) · [обработчики](handlers.md) ·
[конфигурация из файла](configuration.md) · [известные проблемы](known-issues.md)
