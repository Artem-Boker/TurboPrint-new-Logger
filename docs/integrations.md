# Интеграции

## Стандартный `logging`

```python
import logging

from turboprint_logger import install_adapter

adapter = install_adapter(logging.WARNING)
```

> Адаптер **не перенаправляет сообщения**. Он только считает записи по уровням в
> метриках служебного контейнера `logging`.

Ничего не выводится, `exc_info` и `extra` не передаются. Каждый вызов
`install_adapter` добавляет ещё один обработчик, и счётчики удваиваются.
Удаление: `logging.root.removeHandler(adapter)`.

Если нужна реальная пересылка, напишите обработчик сами:

```python
from turboprint_logger import Level, get_logger


class Forward(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        if record.levelno >= logging.ERROR:
            level = Level.ERROR
        elif record.levelno >= logging.WARNING:
            level = Level.WARNING
        elif record.levelno >= logging.INFO:
            level = Level.INFO
        else:
            level = Level.DEBUG
        name = record.name.lower()
        get_logger(name).log(level, record.getMessage(), exception_info=record.exc_info)


logging.getLogger().addHandler(Forward())
```

Имя stdlib-логгера должно подходить под [правила имён](loggers.md), например
`__main__` вызовет ошибку.

## Плагины

```python
from turboprint_logger.core.plugins import load_entry_points, register_filter
from turboprint_logger.interfaces import Filter


@register_filter("MinLength")
class MinLength(Filter):
    def __init__(self, size: int = 1) -> None:
        self.size = size

    def filter(self, record) -> bool:
        return len(record.message) >= self.size


load_entry_points()   # не вызывается автоматически
```

Есть `register_*` и `get_*` для `handler`, `filter`, `formatter`, `processor`.
Группы entry points: `turboprint_logger.handlers`, `.filters`, `.formatters`,
`.processors`.
