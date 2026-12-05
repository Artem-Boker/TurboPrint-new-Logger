# TurboPrint-logger

Потокобезопасная библиотека логирования для Python с цветным выводом, эмодзи в уровнях,
иерархией логгеров, фильтрами, процессорами, ротацией файлов и конфигурацией из JSON/YAML.

- Python **3.14+**
- Лицензия: MIT
- Репозиторий: <https://github.com/Artem-Boker/TurboPrint-logger>

## Возможности

- 18 встроенных уровней (от `TRACE` до `EMERGENCY`) и регистрация собственных
- Иерархия логгеров по имени через точку (`app.db` → `app` → `root`)
- Обработчики: консоль, файл, ротация по размеру/строкам и по времени, буферизация, маршрутизация, callback
- Форматтеры: шаблонный, JSON, plain, regex, callable
- 14 фильтров и 4 процессора (в том числе маскирование секретов)
- Контекст, теги и флаги на уровне логгера и отдельной записи
- Декораторы `@timed`, `@retry`, `@event`, `@deprecated` (sync и async)
- Контейнеры: изолированные наборы логгеров с общими настройками по умолчанию
- Загрузка конфигурации из `.json` / `.yaml` с автоперезагрузкой

## Установка

```bash
pip install TurboPrint-logger
# или
uv add TurboPrint-logger
```

Дополнительные зависимости:

| Extra    | Что добавляет                                  |
|----------|------------------------------------------------|
| `json`   | `orjson`, `msgspec`, `ujson` — быстрый `JSONFormatter` |
| `config` | `pyyaml` — чтение `.yaml` / `.yml` конфигов    |
| `all`    | всё перечисленное                              |

```bash
pip install "TurboPrint-logger[all]"
```

Без extras `JSONFormatter` работает на стандартном `json`.

## Быстрый старт

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)   # по умолчанию порог — INFO

log.debug("Отладочное сообщение")
log.info("Сервер запущен", context={"port": 8000}, tags=["startup"])
log.warning("Диск почти заполнен")
log.error("Не удалось подключиться к БД")
```

> **Важно.** Порог уровня по умолчанию — `Level.INFO`, поэтому `debug` ничего не
> выведет, пока вы не понизите уровень (`log.level.set(...)`) или не измените
> значение по умолчанию для контейнера (см. [Контейнеры](#контейнеры)).

Методы `debug`, `info`, `warning`, `error`, `critical`, `exception` и универсальный
`log(level, message)` принимают одинаковые именованные аргументы:

| Аргумент         | Тип                | Назначение                          |
|------------------|--------------------|-------------------------------------|
| `tags`           | `list[str]`        | теги записи                         |
| `flags`          | `dict[str, bool]`  | флаги записи                        |
| `context`        | `dict[str, Any]`   | произвольные данные                 |
| `exception_info` | `ExcInfo`          | информация об исключении (кроме `exception()`) |

`log.exception("...")` пишет на уровне `ERROR` и подставляет текущее исключение.

Остальные уровни (`TRACE`, `SUCCESS`, `NOTICE` и т. д.) вызываются через `log()`:

```python
log.log(Level.SUCCESS, "Миграция завершена")
```

## Уровни

| Уровень     | Значение | Уровень     | Значение |
|-------------|---------:|-------------|---------:|
| NOTSET      | 0        | SECURITY    | 110      |
| TRACE       | 10       | ERROR       | 120      |
| VERBOSE     | 20       | AUDIT       | 130      |
| DEBUG       | 30       | CRITICAL    | 140      |
| LOG         | 40       | ALERT       | 150      |
| INFO        | 50       | FATAL       | 160      |
| NOTICE      | 60       | EMERGENCY   | 170      |
| SUCCESS     | 70       |             |          |
| PERFORMANCE | 80       |             |          |
| EVENT       | 90       |             |          |
| WARNING     | 100      |             |          |

Собственные уровни:

```python
from turboprint_logger import Level

payment = Level.register("PAYMENT", 125, emoji_alias="money_bag")
log.log(payment, "Платёж принят")

Level.get_by_name("payment")   # LevelType
Level.unregister("PAYMENT")    # True, если удалён
```

Имя и значение не должны совпадать со стандартными или уже зарегистрированными уровнями.

## Обработчики

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.formatters import JSONFormatter
from turboprint_logger.handlers import RotatingFileHandler, StreamHandler

log = get_logger("app")
log.handlers.add(
    StreamHandler(level=Level.INFO),
    RotatingFileHandler(
        "logs/app.log",
        formatter=JSONFormatter(exclude=["frame"]),
        max_bytes=5_000_000,
        backup_count=5,
    ),
)
```

| Класс                     | Назначение |
|---------------------------|------------|
| `StreamHandler`           | вывод в поток (по умолчанию консоль) |
| `BufferedStreamHandler`   | вывод в поток с буфером (`buffer_size`, `flush_interval`) |
| `FileHandler`             | запись в файл (`buffer_size`, `flush_interval`, `truncate_on_open`, `separator`) |
| `RotatingFileHandler`     | ротация по `max_bytes` и/или `max_lines`, `backup_count`, сжатие `compress=True` |
| `TimedRotatingFileHandler`| ротация по времени: `when` = `S`, `M`, `H`, `D`, `MIDNIGHT`, `W` и `interval` |
| `RoutedHandler`           | направляет записи в разные обработчики по условиям `(predicate, handler)` |
| `CallbackHandler`         | передаёт запись в вашу функцию |
| `NullHandler`             | ничего не делает |

У каждого обработчика есть свои `level`, `formatter` и `filters`. Если форматтер
обработчика не задан, используется форматтер логгера.

`RotatingFileHandler` требует хотя бы один из параметров `max_bytes` / `max_lines`.

> **Буферизация.** Файловые обработчики сбрасывают буфер по таймеру
> (`flush_interval`, по умолчанию 60 с), по `flush()` и при закрытии. В конце работы
> программы вызывайте `log.shutdown()` или `container.shutdown()`, чтобы не потерять
> последние записи.

## Форматтеры

```python
from turboprint_logger.formatters import SimpleFormatter

log.formatter.set(
    SimpleFormatter(
        template="[${date} ${time}] ${level_emoji}${level_name} ${logger_name}: ${message}",
        colored=True,
    )
)
```

Шаблон по умолчанию: `[${date} ${time}] ${logger_name} | ${level_name}: ${message}`.

Доступные переменные: `message`, `level`, `level_name`, `level_value`, `level_emoji`,
`logger`, `logger_name`, `date`, `time`, `datetime`, `sequence_id`, `logger_id`,
`context`, `tags`, `flags`, `file`, `function`, `line`.

| Класс               | Назначение |
|---------------------|------------|
| `SimpleFormatter`   | шаблон `string.Template`, форматы даты/времени, цвет |
| `JSONFormatter`     | JSON-строка; `include`, `exclude`, `rename`, `sort_keys` |
| `PlainFormatter`    | только текст сообщения |
| `RegexFormatter`    | замена по регулярному выражению |
| `CallableFormatter` | ваша функция `Record -> str` |

`JSONFormatter` выводит все поля записи (поля, начинающиеся с `_`, пропускаются),
включая объект `frame`. Чтобы убрать лишнее, используйте `exclude=["frame"]` или
перечислите нужные поля в `include`.

## Фильтры

Фильтры можно вешать на логгер (`log.filters.add(...)`) или на обработчик
(`filters=[...]`).

```python
from turboprint_logger.filters import CompositeFilter, LevelFilter, RateLimitFilter
from turboprint_logger import Level

log.filters.add(
    CompositeFilter(
        LevelFilter(level=Level.INFO),
        RateLimitFilter(rate=10, per=1.0),
    )
)
```

| Фильтр            | Что делает |
|-------------------|------------|
| `LevelFilter`     | пропускает по минимальному/максимальному/списку уровней |
| `NameFilter`      | по имени логгера (режимы и регулярное выражение) |
| `TagFilter`       | по тегам: нужны все теги из `include` и нет ни одного из `exclude` |
| `FlagFilter`      | по флагам (`enabled`, `disabled`, `match_all`) |
| `ContextFilter`   | по значениям в контексте |
| `AttributeFilter` | по полю записи: `full`, `startswith`, `endswith`, `in` |
| `RegexFilter`     | по регулярному выражению |
| `ExceptionFilter` | по типам исключений |
| `TimeFilter`      | по времени суток (`start`, `end`) |
| `SamplingFilter`  | пропускает долю записей (`rate` от 0 до 1) |
| `RateLimitFilter` | ограничение частоты (token bucket) |
| `CooldownFilter`  | не чаще одного раза за `cooldown` секунд |
| `CompositeFilter` | объединяет фильтры по И / ИЛИ |
| `CallableFilter`  | ваша функция `Record -> bool` |

## Процессоры

Процессоры изменяют запись до форматирования.

```python
from turboprint_logger.processors import MessageContextProcessor, SecurityProcessor

log.processors.add(
    SecurityProcessor(),                 # маскирует чувствительные ключи в context
    MessageContextProcessor(env="prod"), # подставляет ${env} в сообщение
)

log.info("login", context={"user": "bob", "password": "secret"})
# context: {'user': 'bob', 'password': '******'}
```

| Процессор                | Назначение |
|--------------------------|------------|
| `SecurityProcessor`      | маскирует значения по шаблонам имён ключей (`sensitive_patterns`, `mask_char`) |
| `MessageContextProcessor`| подстановка `${ключ}` из контекста в текст сообщения |
| `FieldsProcessor`        | переименование, удаление и добавление полей |
| `CallbackProcessor`      | ваши функции `on_start` / `on_end` |

## Контекст, теги и флаги

```python
log.context.update(service="api")
log.tags.add("backend")
log.flags.update(verbose=True)

# временные значения только внутри блока
with log.context.temporary(request_id="r-42"):
    log.info("Обработка запроса")

log.flags.is_enabled("verbose")   # True
```

Метрики по уровням доступны через `log.metrics.items()`, включение и выключение
логгера — через `log.status.logger.enable()` / `.disable()`.

## Иерархия логгеров

```python
parent = get_logger("shop")
child = get_logger("shop.api")

child.parent is parent   # True
```

Имя без точек наследуется от `root`. Если у дочернего логгера не задан уровень,
он берётся от родителя на момент создания. `log.clone("новое.имя")` создаёт
копию настроек.

## Контейнеры

Контейнер хранит логгеры и значения по умолчанию для новых логгеров.

```python
from turboprint_logger import Config, Container, Level
from turboprint_logger.handlers import StreamHandler

container = Container.get_container("service")
container.defaults.level.set(Level.INFO)
container.defaults.handlers.add(StreamHandler())

# настройки для всех логгеров с префиксом "service.db"
container.set_default_config_for("service.db", Config(level=Level.DEBUG))

log = container.get_logger("service.db.pool")
```

Контейнер по умолчанию (`get_default_container()`) использует `StreamHandler`
с цветным `SimpleFormatter` и уровень `INFO`.

```python
container.flush()      # сбросить буферы
container.shutdown()   # сбросить и закрыть всё
```

## Конфигурация из файла

Поддерживаются `.json` и `.yaml` / `.yml` (для YAML нужен extra `config`).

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

```python
from turboprint_logger import ConfigManager, get_logger

config = ConfigManager()
config.load_file("logging.yaml")           # merge=True — добавить к существующим настройкам
config.enable_auto_reload("logging.yaml")  # следить за изменениями файла
config.disable_auto_reload()

log = get_logger("app")
```

Компоненты задаются как `name` (имя класса) и `kwargs`. Допустимые ключи логгера:
`level`, `formatter`, `handlers`, `filters`, `processors`, `context`, `tags`,
`flags`, `propagate`, `status`. Уровни в конфиге — строки (`"DEBUG"`).

## Интеграция со стандартным `logging`

```python
import logging
from turboprint_logger import install_adapter

install_adapter()   # перенаправляет записи корневого logging-логгера в turboprint
logging.getLogger("lib").warning("из stdlib")
```

Записи попадают в turboprint-логгер с тем же именем. Исключения (`exc_info`) передаются
как информация об исключении, а `extra` и прочие поля записи — в `context`.
Повторный вызов с тем же уровнем возвращает уже установленный адаптер.

## Декораторы

```python
from turboprint_logger.decorators import deprecated, event, retry, timed

@timed(logger="app")
def build() -> None: ...

@retry(max_attempts=3, delay=0.5, backoff=2.0, logger="app")
def fetch() -> str: ...

@event(logger="app")
def add(a: int, b: int) -> int:
    return a + b

@deprecated(logger="app")
def old_api() -> None: ...
```

| Декоратор     | Что логирует |
|---------------|--------------|
| `@timed`      | время выполнения (уровень `EVENT`) |
| `@retry`      | попытки, успех и итоговую ошибку; повторяет с экспоненциальной задержкой |
| `@event`      | вход, выход с результатом и исключения |
| `@deprecated` | предупреждение при каждом вызове |

Все декораторы работают с обычными и `async`-функциями. Параметр `logger` принимает
имя или объект `Logger`; сообщения настраиваются шаблонами `${function}`, `${duration}` и т. д.
Учтите: сообщения `@timed` и `@event` идут на уровне `EVENT` (90), `@retry` — на
`SUCCESS`, `WARNING` и `ERROR`, поэтому при высоком пороге часть сообщений
не будет видна.

## Завершение работы

```python
log.flush()       # сбросить буферы обработчиков
log.shutdown()    # сбросить, закрыть обработчики, отключить логгер
```


## Разработка

Проект собирается через [uv](https://docs.astral.sh/uv/) и управляется сессиями [nox](https://nox.thea.codes/).

```bash
uv sync --all-groups

nox -s tests         # pytest
nox -s lints         # ruff check + ty
nox -s formats       # ruff check --fix + ruff format
nox -s check_format  # проверка форматирования без правок
nox -s security      # detect-secrets, bandit, pip-audit
nox -s builds        # сборка в dist/
nox -s docs          # Sphinx (нужна папка docs/)
nox -s clean         # очистка кэшей и артефактов
```

Без аргументов `nox` запускает: `clean`, `security`, `lints`, `formats`, `tests`, `builds`, `docs`.

## Структура пакета

```
src/turboprint_logger/
├── core/          # Logger, Container, Config, Level, Record, плагины
├── handlers/      # обработчики
├── formatters/    # форматтеры
├── filters/       # фильтры
├── processors/    # процессоры
├── decorators/    # timed, retry, event, deprecated
├── managers/      # менеджеры уровня, контекста, тегов, флагов, метрик, конфигурации
├── integrations/  # интеграции
├── interfaces/    # базовые интерфейсы Handler, Filter, Formatter, Processor
├── exceptions/    # иерархия исключений
└── utils/
```

## Лицензия

MIT
