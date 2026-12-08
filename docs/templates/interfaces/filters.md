# Шаблон: Filter

Базовый класс — `turboprint_logger.interfaces.Filter`.

## Интерфейс

```python
from abc import abstractmethod

from turboprint_logger.interfaces import Filter
from turboprint_logger.core.record import Record


class Filter(ABC):
    @abstractmethod
    def filter(self, record: Record) -> bool:
        """True — пропустить запись, False — отбросить."""

    def __invert__(self) -> Filter:
        """~filter — инвертированный фильтр (реализован в базовом классе)."""
```

## Шаблон

```python
from turboprint_logger.interfaces import Filter


class MinLengthFilter(Filter):
    def __init__(self, min_length: int) -> None:
        self._min_length = min_length

    def filter(self, record) -> bool:
        return len(record.message) >= self._min_length
```

## Использование

```python
log.filters.add(MinLengthFilter(3))

log.filters.add(~MinLengthFilter(3))   # инверсия
log.filters.add(filt1 & filt2)          # И
log.filters.add(filt1 | filt2)          # ИЛИ
```

`&`, `|` и `~` работают для любых фильтров: операторы определены в базовом
`Filter` (инверсия через внутренний `_NegatedFilter`).

## Рекомендации

- Фильтр вызывается для каждой записи — держите `filter` быстрым.
- Если фильтр хранит состояние (как `RateLimitFilter` — token bucket,
  `CooldownFilter`), защищайте его блокировкой: записи идут из разных потоков.
- Для объединения нескольких условий можно наследовать `CompositeFilter`
  (режимы И / ИЛИ) или использовать `CallbackFilter` для простой функции
  `Record -> bool`.
