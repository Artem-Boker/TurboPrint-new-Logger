# Коллекции

`handlers`, `filters`, `processors`, `tags`.

| Метод               | Результат                                     |
| ------------------- | --------------------------------------------- |
| `add(*items)`       | добавить                                      |
| `get()`             | `tuple`; у тегов — `set`                      |
| `remove(item)`      | `True`, если элемент был                      |
| `clear()`           | очистить                                      |
| `copy()`            | копия типа `CollectionMixin`                  |
| `temporary(*items)` | заменить набор; `replace=False` — дополнить   |

Блокировка удерживается весь блок `temporary`.
