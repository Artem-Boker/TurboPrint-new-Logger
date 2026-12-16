# Интеграции

## Стандартный `logging`

```python
import logging

from turboprint_logger import install_adapter

adapter = install_adapter(logging.WARNING)
logging.getLogger("lib").warning("будет только посчитано")
logging.root.removeHandler(adapter)
```

> Адаптер **не перенаправляет сообщения**. Он только считает записи по уровням в
> метриках служебного контейнера `logging`.

Каждый вызов `install_adapter` добавляет ещё один обработчик, и счётчики удваиваются.
Имя stdlib-логгера должно быть допустимым для TurboPrint.

### Настоящая пересылка

```python
import logging

from turboprint_logger import Level, get_logger


class Forward(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        if record.levelno >= logging.CRITICAL:
            level = Level.CRITICAL
        elif record.levelno >= logging.ERROR:
            level = Level.ERROR
        elif record.levelno >= logging.WARNING:
            level = Level.WARNING
        elif record.levelno >= logging.INFO:
            level = Level.INFO
        else:
            level = Level.DEBUG
        get_logger("stdlib").log(
            level,
            record.getMessage(),
            context={"source": record.name},
            exception_info=record.exc_info,
        )


forward = Forward()
logging.getLogger().addHandler(forward)
logging.getLogger("lib").warning("переслано")
logging.getLogger().removeHandler(forward)
```

## Плагины

Встроенные компоненты уже зарегистрированы под именами классов. Свой класс:

```python
from turboprint_logger.core.plugins import get_filter, register_filter
from turboprint_logger.interfaces import Filter


@register_filter("MinLength")
class MinLength(Filter):
    def __init__(self, size: int = 1) -> None:
        self.size = size

    def filter(self, record) -> bool:
        return len(record.message) >= self.size


assert get_filter("MinLength") is MinLength
```

Есть `register_*` и `get_*` для `handler`, `filter`, `formatter`, `processor`.
Повторная регистрация имени другим классом вызывает
`PluginAlreadyRegisteredError`.

## Entry points

```toml
[project.entry-points."turboprint_logger.filters"]
MinLength = "my_package.filters:MinLength"
```

Группы: `turboprint_logger.handlers`, `.filters`, `.formatters`, `.processors`.
Автоматически они не загружаются:

```python
from turboprint_logger.core.plugins import load_entry_points

load_entry_points(silent=False)   # silent=True только сообщает об ошибках в stderr
```
