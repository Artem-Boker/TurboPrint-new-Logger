# Интерфейс менеджеров

Базовые классы из `managers/_mixins.py`.

| Класс             | Возможности                                                 |
| ----------------- | ----------------------------------------------------------- |
| `CollectionMixin` | `get`, `add`, `remove`, `clear`, `copy`, `len`, `in`, индекс, итерация |
| `ItemMixin`       | `get`, `set`, `copy`; значение по умолчанию — `default`     |
| `TemporaryMixin`  | `temporary(...)`                                            |

```python
from turboprint_logger.managers._mixins import CollectionMixin, ItemMixin


class TargetsManager(CollectionMixin[str]):
    pass


class AliasManager(ItemMixin[str]):
    default = "none"
```

`ContextManager` и `FlagsManager` реализованы на `contextvars`.
