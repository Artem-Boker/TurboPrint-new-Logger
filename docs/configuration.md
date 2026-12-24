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
преобразуются из строк. `min_level`, `max_level` и `allowed_levels` тоже.

## Переменные окружения

`load_file` и `parse_file` подставляют в строки `${NAME}` и `${NAME:значение}` (по
умолчанию). Если переменной нет и значения по умолчанию нет — `ConfigSpecError`.
Строка, целиком состоящая из одной подстановки, преобразуется в `bool`, `int` или
`float`, если это возможно. `apply(dict)` ничего не подставляет.

> Подстановка затрагивает и шаблоны форматтеров: `"${message}"` в файле считается
> переменной окружения, а экранирования нет. Свой шаблон задавайте из кода или через
> `apply(dict)`.

## Что можно создать

Из файла можно создать только то, чьи аргументы выражаются данными:
`CallbackHandler`, `RoutedHandler` и другой `stream` так не задать.

## Применение

- `load_file(path)` читает и применяет; `parse_file` только читает; `apply(dict)`
  применяет готовый словарь.
- По умолчанию указанные коллекции заменяются; `merge=True` дополняет их.
- Меняются только перечисленные ключи.
- Заменённые обработчики **не закрываются** (в отличие от `Logger.configure`).
- Размер файла — до 10 МБ, кодировка UTF-8.
- Сначала проверяются и создаются все компоненты, затем меняются логгеры. Ошибка в
  описании ничего не меняет; исключение — недопустимое имя логгера: предыдущие
  логгеры к этому моменту уже изменены.
- `apply_logger(logger, dict)` настраивает один переданный логгер.

## Расширение

```python
import tomllib

manager.register_parser("toml", tomllib.loads)
```

Расширение файла выбирает парсер. Свои классы компонентов регистрируются через
[плагины](integrations.md#плагины).
