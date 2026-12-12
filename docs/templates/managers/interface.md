# Интерфейс менеджеров

Миксины из `managers/_mixins.py` — внутреннее API, может меняться.

| Миксин            | Методы                                                  |
| ----------------- | ------------------------------------------------------- |
| `CollectionMixin` | `get`, `add`, `remove`, `clear`, `copy`, `len`, `in`, итерация |
| `ItemMixin`       | `get`, `set`, `copy`; атрибут класса `default`          |
| `TemporaryMixin`  | `temporary(...)`                                        |

```python
from turboprint_logger.managers._mixins import CollectionMixin, ItemMixin


class TargetsManager(CollectionMixin[str]):
    pass


class AliasManager(ItemMixin[str]):
    default = "none"
```

`ContextManager` и `FlagsManager` реализованы отдельно, на `contextvars`.
