# Значения и словари

| Менеджер    | Изменение        | `temporary`                      |
| ----------- | ---------------- | -------------------------------- |
| `level`     | `set(level)`     | `temporary(level)`               |
| `formatter` | `set(formatter)` | `temporary(formatter)`           |
| `context`   | `update(**kw)`   | `temporary(replace=False, **kw)` |
| `flags`     | `update(**kw)`   | `temporary(replace=False, **kw)` |

У всех есть `get()` и `copy()`. У `context` и `flags` — `clear`, `keys`, `values`,
`items`, `[]`, `del`.
