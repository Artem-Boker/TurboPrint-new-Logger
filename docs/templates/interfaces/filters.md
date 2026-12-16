# Шаблон: Filter

```python
from turboprint_logger.interfaces import Filter


class MinLengthFilter(Filter):
    def __init__(self, size: int) -> None:
        self.size = size

    def filter(self, record) -> bool:
        return len(record.message) >= self.size


log.filters.add(MinLengthFilter(3))
log.filters.add(~MinLengthFilter(300))
```

`True` — пропустить. Фильтр вызывается для каждой записи, держите его быстрым.
Что происходит при исключении, описано в разделе
[об ошибках](../../filters.md#ошибки-в-фильтрах).
