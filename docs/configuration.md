# Конфигурация из файла

JSON поддерживается сразу, для YAML нужен `PyYAML`.

```yaml
# logging.yaml
loggers:
  app:
    level: DEBUG
    handlers:
      - name: StreamHandler
        kwargs:
          level: INFO
          formatter:
            name: SimpleFormatter
            kwargs:
              template: "${level_name} ${logger_name}: ${message}"
      - name: RotatingFileHandler
        kwargs:
          file_path: logs/app.log
          max_bytes: 1000000
          backup_count: 3
    processors:
      - SecurityProcessor
    tags: [backend]
    context:
      service: api
```

```python
from pathlib import Path

from turboprint_logger import ConfigManager

Path("logging.json").write_text(
    '{"loggers": {"app": {"level": "DEBUG", "handlers": ["StreamHandler"]}}}',
    encoding="utf-8",
)

manager = ConfigManager()                 # или ConfigManager(container)
manager.load_file("logging.json")
manager.enable_auto_reload("logging.json", interval=1.0)
manager.disable_auto_reload()
```

## Структура

Корень — объект с ключом `loggers`; прочие ключи игнорируются. Имя `root` настраивает
корневой логгер.

| Ключ логгера                        | Тип                                |
| ----------------------------------- | ---------------------------------- |
| `level`                             | имя уровня                         |
| `formatter`                         | имя или `{name, kwargs}`           |
| `handlers`, `filters`, `processors` | список имён или `{name, kwargs}`   |
| `context`, `flags`                  | объект                             |
| `tags`                              | список                             |
| `propagate`, `status`               | `bool`                             |

`status` — одно булево значение (выключатель логгера). Имя компонента — имя класса.
`kwargs` передаются в конструктор. У обработчика `level`, `formatter` и `filters`
преобразуются из строк.

Из файла можно создать только то, чьи аргументы выражаются данными:
`CallbackHandler`, `RoutedHandler` и другой `stream` так не задать. `LevelFilter`
из файла сейчас [не настраивается](known-issues.md).

## Применение

- `load_file(path)` читает и применяет; `parse_file` только читает; `apply(dict)`
  применяет готовый словарь.
- По умолчанию указанные коллекции заменяются; `merge=True` дополняет их.
- Меняются только перечисленные ключи.
- Заменённые обработчики **не закрываются** (в отличие от `Logger.configure`).
- Размер файла — до 10 МБ, кодировка UTF-8.
- Применение не атомарно: при ошибке часть настроек уже может быть изменена.

## Автоперезагрузка

Фоновый поток проверяет время изменения и размер файла каждые `interval` секунд и
применяет его с `merge=False`. Ошибка выводится в `stderr`, попытка повторяется.
`load_initial=False` пропускает первую загрузку. Состояние —
`is_auto_reload_enabled()`.

## Расширение

```python
import tomllib

manager.register_parser("toml", tomllib.loads)
```

`register_factory(kind, factory)` заменяет способ создания компонентов вида
`formatter`, `filter`, `handler` или `processor`. Свои классы регистрируются через
[плагины](integrations.md#плагины).
