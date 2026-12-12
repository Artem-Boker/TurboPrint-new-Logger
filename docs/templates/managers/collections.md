# Коллекции

`handlers`, `filters`, `processors`, `tags`.

| Метод                | Результат                                 |
| -------------------- | ----------------------------------------- |
| `add(*items)`        | добавить                                  |
| `get()`              | `tuple`; у тегов `set`                    |
| `remove(item)`       | `True`, если был                          |
| `clear()`            | очистить                                  |
| `copy()`             | копия; всегда базовый `CollectionMixin`   |
| `temporary(*items)`  | заменить набор; `replace=False` — дополнить |

```python
from turboprint_logger.handlers import NullHandler

with log.handlers.temporary(NullHandler()):
    log.info("никуда")
```

Блокировка удерживается весь блок `temporary`.
