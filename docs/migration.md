# Миграция

## Со стандартного `logging`

### Уровни

| `logging` | TurboPrint | Значение |
| --------- | ---------- | -------: |
| NOTSET    | NOTSET     |        0 |
| DEBUG     | DEBUG      |       30 |
| INFO      | INFO       |       50 |
| WARNING   | WARNING    |      100 |
| ERROR     | ERROR      |      120 |
| CRITICAL  | CRITICAL   |      140 |

Числовые значения TurboPrint отличаются от `logging` (там `DEBUG=10`,
`INFO=20`, ...) — не сравнивайте значения уровней напрямую, используйте
`Level.get_by_value()` / `.value` осознанно.

Дополнительные уровни: `TRACE`, `VERBOSE`, `LOG`, `NOTICE`, `SUCCESS`,
`PERFORMANCE`, `EVENT`, `SECURITY`, `AUDIT`, `ALERT`, `FATAL`, `EMERGENCY`.

### Код

```python
# было
import logging
log = logging.getLogger("app")
log.info("hello", extra={"port": 8000})

# стало
from turboprint_logger import get_logger
log = get_logger("app")
log.info("hello", context={"port": 8000})
```

| `logging`                         | TurboPrint                         |
| --------------------------------- | ---------------------------------- |
| `logging.getLogger(name)`         | `get_logger(name)`                 |
| `log.setLevel(...)` / `log.level` | `log.level.set(...)` / `.get()`    |
| `extra={...}`                     | `context={...}`                    |
| `Handler` + `addHandler`          | `log.handlers.add(...)`            |
| `log.removeHandler(h)`            | `log.handlers.remove(h)`           |
| `Formatter(fmt)`                  | `SimpleFormatter(template=...)`    |
| `filter`                          | `log.filters.add(...)`             |
| `log.disabled`                    | `log.status.logger.disable()`      |
| `basicConfig`                     | контейнер / `Config` / YAML-конфиг |

Постепенная миграция — через адаптер:

```python
from turboprint_logger import install_adapter
install_adapter()   # stdlib logging → turboprint
```

### Обработчики

| `logging`                           | TurboPrint                 |
| ----------------------------------- | -------------------------- |
| `StreamHandler`                     | `StreamHandler`            |
| `FileHandler`                       | `FileHandler`              |
| `RotatingFileHandler`               | `RotatingFileHandler`      |
| `TimedRotatingFileHandler`          | `TimedRotatingFileHandler` |
| `logging.handlers.BufferingHandler` | `BufferedStreamHandler`    |
| `logging.NullHandler`               | `NullHandler`              |

## Между версиями TurboPrint

### 0.3.x → 0.4.x

- `LevelRegistry` переименован в `LevelType`;
- процессоры разделены на внутренние и внешние;
- декораторы получили поддержку `async`.

При апгрейде проверяйте секцию `### Breaking Changes` / `Code Refactoring` в
[CHANGELOG.md](https://github.com/Artem-Boker/TurboPrint-logger/blob/main/CHANGELOG.md).
