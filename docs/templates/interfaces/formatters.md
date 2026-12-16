# Шаблон: Formatter

```python
from turboprint_logger.handlers import StreamHandler
from turboprint_logger.interfaces import Formatter


class PrefixFormatter(Formatter):
    def __init__(self, prefix: str) -> None:
        self.prefix = prefix

    def format(self, record) -> str:
        return f"{self.prefix} {record.level.name} {record.message}"


log.handlers.add(StreamHandler(formatter=PrefixFormatter("[my]")))
```

Имя уровня — `record.level.name`, имя логгера — `record.logger.name`. Один
форматтер может вызываться из разных потоков, не храните в нём изменяемое
состояние.
