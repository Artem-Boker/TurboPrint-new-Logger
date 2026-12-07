# Конфигурация из файла

Поддерживаются `.json` и `.yaml` / `.yml` (для YAML нужен extra `config`).

## Пример

```yaml
# logging.yaml
loggers:
  app:
    level: DEBUG
    formatter:
      name: SimpleFormatter
      kwargs:
        template: "${level_name} ${logger_name}: ${message}"
    handlers:
      - name: StreamHandler
        kwargs:
          level: INFO
      - name: RotatingFileHandler
        kwargs:
          file_path: logs/app.log
          max_bytes: 1000000
          backup_count: 3
    processors:
      - name: SecurityProcessor
    tags: [backend]
    context:
      service: api
    flags:
      verbose: true
```

## Загрузка

```python
from turboprint_logger import ConfigManager, get_logger

config = ConfigManager()
config.load_file("logging.yaml")           # merge=True — добавить к существующим настройкам
config.enable_auto_reload("logging.yaml")  # следить за изменениями файла
config.disable_auto_reload()

log = get_logger("app")   # конфиг применится к логгеру
```

## Формат

Компоненты задаются как `name` (имя класса) и `kwargs`.

Допустимые ключи логгера:

| Ключ         | Тип                     |
| ------------ | ----------------------- |
| `level`      | строка (`"DEBUG"`)      |
| `formatter`  | `{name, kwargs}`        |
| `handlers`   | список `{name, kwargs}` |
| `filters`    | список `{name, kwargs}` |
| `processors` | список `{name, kwargs}` |
| `context`    | словарь                 |
| `tags`       | список строк            |
| `flags`      | словарь `str: bool`     |
| `propagate`  | `bool`                  |
| `status`     | словарь переключателей  |

Имена классов — как в коде: `SimpleFormatter`, `RotatingFileHandler`,
`SecurityProcessor`, `LevelFilter` и т. д.

## Класс Config в коде

```python
from turboprint_logger import Config, Level
from turboprint_logger.handlers import StreamHandler

Config(
    level=Level.DEBUG,
    formatter=...,        # объект Formatter
    handlers=[StreamHandler()],
    filters=[...],
    processors=[...],
    context={"service": "api"},
    tags=["backend"],
    flags={"verbose": True},
    propagate=True,
)
```

`Config` передаётся в `get_logger(name, config)`, `log.configure(config)`,
`container.configure(config)` и `container.set_default_config_for(prefix, config)`.

## Планы

В ROADMAP заявлены: JSON Schema для конфигурации, слоистая конфигурация
(defaults → файл → переменные окружения → код), интерполяция `${ENV}` и
`${ENV:default}`, гранулярная горячая перезагрузка.
