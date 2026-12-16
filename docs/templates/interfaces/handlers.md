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


handler = ListHandler()
log.handlers.add(handler)
log.info("привет")
assert len(handler.lines) == 1
```

- `emit` и `close` обязательны; форматирование выполняет `emit`.
- Уровень и фильтры проверяет `handle`, переопределять его не нужно.
- Вызовы идут из разных потоков: защищайте общее состояние блокировкой.
- Делайте `close` безопасным для повторного вызова: он вызывается при `shutdown` и
  при завершении интерпретатора.
- Если есть буфер, добавьте метод `flush` — его вызовет `log.flush()`.
