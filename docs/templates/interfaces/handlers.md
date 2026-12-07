# Шаблон: Handler

Базовые классы — `turboprint_logger.interfaces.Handler` (sync) и
`turboprint_logger.interfaces.AsyncHandler`.

## Интерфейс Handler

```python
from abc import abstractmethod

from turboprint_logger import Level
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter, Formatter, Handler


class Handler(ABC):
    def __init__(
        self,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
    ) -> None: ...

    def handle(self, record: Record) -> None:
        """Порог уровня + фильтры + emit (реализовано в базовом классе)."""

    @abstractmethod
    def emit(self, record: Record) -> None: ...   # вывод записи

    @abstractmethod
    def close(self) -> None: ...                  # освобождение ресурсов
```

## Шаблон

```python
from turboprint_logger.interfaces import Handler


class EchoHandler(Handler):
    def emit(self, record) -> None:
        print(record.message)     # форматтер уже применён

    def close(self) -> None:
        pass                      # закрыть файлы, сокеты и т.п.
```

## Шаблон асинхронного обработчика

```python
from turboprint_logger.interfaces import AsyncHandler


class WebhookHandler(AsyncHandler):
    async def emit(self, record) -> None:
        await send(record.message)

    async def close(self) -> None:
        await client.aclose()
```

## Использование

```python
log.handlers.add(
    EchoHandler(level=Level.INFO, formatter=JSONFormatter(), filters=[...])
)
```

## Рекомендации

- Форматирование записи к строке выполняется **до** `emit` — в `emit` приходят
  уже отфильтрованные записи. Посмотрите `StreamHandler` как образец.
- `close()` обязательно реализуйте: он вызывается из `log.shutdown()` /
  `container.shutdown()`.
- Буферизацию (накопление записей) смотрите в `BufferedStreamHandler` и
  `FileHandler`: параметр `buffer_size` и таймер `flush_interval`.
- Не храните записи дольше сессии — память под записями не освобождается
  автоматически.
