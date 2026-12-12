# Конфигурация из файла

JSON поддерживается сразу, для YAML установите `PyYAML`.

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
from turboprint_logger import ConfigManager

manager = ConfigManager()                    # или ConfigManager(container)
manager.load_file("logging.yaml")
manager.enable_auto_reload("logging.yaml", interval=1.0)
manager.disable_auto_reload()
```

## Ключи логгера

| Ключ                                | Тип                                 |
| ----------------------------------- | ----------------------------------- |
| `level`                             | имя уровня                          |
| `formatter`                         | имя или `{name, kwargs}`            |
| `handlers`, `filters`, `processors` | список имён или `{name, kwargs}`    |
| `context`, `flags`                  | словарь                             |
| `tags`                              | список                              |
| `propagate`, `status`               | `bool`                              |

`status` — одно булево значение (статус `logger`); словарь будет прочитан как `true`.

## Поведение

- По умолчанию указанные коллекции заменяются; `merge=True` дополняет их.
- Изменяются только перечисленные ключи.
- Заменённые обработчики **не закрываются** (в отличие от `Logger.configure`).
- Автоперезагрузка применяет файл с `merge=False`; ошибка выводится в `stderr`.
- Размер файла — до 10 МБ.

Свои компоненты и форматы регистрируются так:

```python
import tomllib

manager.register_parser("toml", tomllib.loads)
```

Классы — через [плагины](integrations.md#плагины).

## Config в коде

Поля: `level`, `formatter`, `processors`, `handlers`, `filters`, `propagate`,
`status`, `context`, `tags`, `flags`. Пустые списки при создании логгера считаются
незаданными.
