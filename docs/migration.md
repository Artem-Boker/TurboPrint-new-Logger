# Переход со стандартного `logging`

| `logging`          | TurboPrint                                   |
| ------------------ | -------------------------------------------- |
| `getLogger(name)`  | `get_logger(name)`                           |
| `setLevel(...)`    | `log.level.set(Level.X)`                     |
| `extra={...}`      | `context={...}`                              |
| `exc_info=True`    | `exception_info=sys.exc_info()`              |
| `addHandler(h)`    | `log.handlers.add(h)`                        |
| `addFilter(f)`     | `log.filters.add(f)`                         |
| `Formatter(fmt)`   | `SimpleFormatter(template)`                  |
| `disabled = True`  | `log.status.logger.disable()`                |
| `basicConfig`      | `Config`, контейнер или файл конфигурации    |
| `BufferingHandler` | ближайший аналог — `BufferedStreamHandler`   |

## Отличия, о которых стоит помнить

- Числа уровней другие: `DEBUG=30`, `INFO=50`, `WARNING=110`, `ERROR=130`,
  `CRITICAL=150`.
- Обработчики родителей **не вызываются**. По цепочке идут процессоры и фильтры.
- `%`-аргументов нет: используйте f-строки.
- Время в записях — UTC.
- Готовой пересылки из `logging` нет, см. [интеграции](integrations.md).

## Между версиями

В 0.3.1 `LevelRegistry` переименован в `LevelType`. Остальное — в
[CHANGELOG](../CHANGELOG.md).
