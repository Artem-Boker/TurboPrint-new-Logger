# Миграция с `logging`

| `logging`                 | TurboPrint                               |
| ------------------------- | ---------------------------------------- |
| `getLogger(name)`         | `get_logger(name)`                       |
| `setLevel(...)`           | `log.level.set(Level.X)`                 |
| `extra={...}`             | `context={...}`                          |
| `addHandler(h)`           | `log.handlers.add(h)`                    |
| `addFilter(f)`            | `log.filters.add(f)`                     |
| `Formatter(fmt)`          | `SimpleFormatter(template)`              |
| `disabled = True`         | `log.status.logger.disable()`            |
| `basicConfig`             | `Config`, контейнер или файл             |
| `BufferingHandler`        | ближайший аналог `BufferedStreamHandler` |

Отличия:

- Числа уровней другие: `DEBUG=30`, `INFO=50`, `WARNING=100`, `ERROR=120`,
  `CRITICAL=140`.
- Обработчики родителей не вызываются, по цепочке идут только процессоры.
- Нет `%`-аргументов: `log.info(f"port {port}")`.
- Готовой пересылки из `logging` нет, см. [интеграции](integrations.md).

## Между версиями

В 0.3.1 `LevelRegistry` переименован в `LevelType`. Остальное — в
[CHANGELOG](../CHANGELOG.md).
