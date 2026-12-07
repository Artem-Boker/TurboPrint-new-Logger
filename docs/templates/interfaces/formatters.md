# Шаблон: Formatter

Базовый класс — `turboprint_logger.interfaces.Formatter`.

## Интерфейс

```python
from abc import abstractmethod

from turboprint_logger.interfaces import Formatter
from turboprint_logger.core.record import Record


class Formatter(ABC):
    @abstractmethod
    def format(self, record: Record) -> str:
        """Превратить запись в строку."""
```

## Шаблон

```python
from turboprint_logger.interfaces import Formatter


class MyFormatter(Formatter):
    def __init__(self, prefix: str = "") -> None:
        self._prefix = prefix

    def format(self, record) -> str:
        # доступно всё: record.message, record.level_name, record.context,
        # record.tags, record.flags, record.sequence_id, record.frame ...
        return f"{self._prefix}{record.level_name} {record.message}"
```

## Использование

```python
log.formatter.set(MyFormatter("[my]"))
# или на конкретном обработчике:
StreamHandler(formatter=MyFormatter())
```

## Рекомендации

- Форматтер должен быть потокобезопасным и не хранить изменяемое состояние
  между вызовами `format` — записи обрабатываются из разных потоков.
- Не бросайте исключения из `format`: при ошибке вывод записи не гарантирован.
- Для включения/исключения полей посмотрите реализацию `JSONFormatter`
  (`include`, `exclude`, `rename`, `sort_keys`).
