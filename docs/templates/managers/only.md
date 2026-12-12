# Значения и словари

| Менеджер    | Изменение            | `temporary`                          |
| ----------- | -------------------- | ------------------------------------ |
| `level`     | `set(level)`         | `temporary(level)`                   |
| `formatter` | `set(formatter)`     | `temporary(formatter)`               |
| `context`   | `update(**kw)`       | `temporary(replace=False, **kw)`     |
| `flags`     | `update(**kw)`       | `temporary(replace=False, **kw)`     |

У всех есть `get()` и `copy()`. У словарей — `clear`, `keys`, `values`, `items`,
`[]`, `del`. `flags.clear()` возвращает флаги, заданные при создании менеджера.
Метода `remove` у `formatter` нет.
