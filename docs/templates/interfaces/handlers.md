# Шаблон: Handler

```python
from turboprint_logger import Level
from turboprint_logger.interfaces import Handler


class ListHandler(Handler):
    def __init__(self, level=Level.NOTSET, formatter=None, filters=None) -> None:
        super().__init__(level, formatter, filters)
        self.lines: list[str] = []

    def emit(self, record) -> None:
        formatter = self.formatter or record.logger.formatter.get()
        self.lines.append(formatter.format(record))

    def close(self) -> None:
        pass
```

- `emit` и `close` обязательны. Форматирование делает сам `emit`.
- Уровень и фильтры проверяет `handle`.
- Вызовы идут из разных потоков: защищайте общее состояние блокировкой.
- `close` вызывается при `shutdown`, а также при завершении интерпретатора; делайте
  его безопасным для повторного вызова.
- Асинхронного базового класса нет.
