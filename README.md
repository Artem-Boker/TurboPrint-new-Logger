# TurboPrint-logger

> Быстрый, структурированный и расширяемый логгер для Python: 18 уровней,
> теги, контекст, двусторонние процессоры, фильтры, ротация файлов,
> YAML/JSON-конфигурация и мост к стандартному `logging`.

**Версия:** 0.4.1 · **Python:** 3.14+ · **Лицензия:** MIT

`TurboPrint-logger` — альтернатива стандартному `logging` с более богатой
моделью записи и плагинной архитектурой. Обязательных зависимостей всего две
(`colorama`, `emoji`), а быстрые JSON-энкодеры и PyYAML подключаются
опционально.

## Содержание

- [TurboPrint-logger](#turboprint-logger)
  - [Содержание](#содержание)
  - [Возможности](#возможности)
  - [Установка](#установка)
  - [Быстрый старт](#быстрый-старт)
  - [Уровни](#уровни)
    - [Свои уровни](#свои-уровни)
  - [Запись `Record`](#запись-record)
    - [Проверка уровня до построения записи](#проверка-уровня-до-построения-записи)
    - [Протокол `__log__`](#протокол-__log__)
  - [Логгеры и менеджеры](#логгеры-и-менеджеры)
  - [Обработчики](#обработчики)
    - [Сигнатуры](#сигнатуры)
  - [Форматтеры](#форматтеры)
    - [Поля шаблона `SimpleFormatter`](#поля-шаблона-simpleformatter)
  - [Фильтры](#фильтры)
  - [Процессоры](#процессоры)
  - [Декораторы](#декораторы)
  - [Конфигурация](#конфигурация)
    - [Через код](#через-код)
    - [YAML / JSON](#yaml--json)
    - [Применение и автоперезагрузка](#применение-и-автоперезагрузка)
  - [Контейнеры и глобальные компоненты](#контейнеры-и-глобальные-компоненты)
    - [Значения по умолчанию](#значения-по-умолчанию)
  - [Интеграция со стандартным `logging`](#интеграция-со-стандартным-logging)
  - [Плагины](#плагины)
  - [Свои компоненты](#свои-компоненты)
    - [Свой обработчик](#свой-обработчик)
    - [Свой форматтер](#свой-форматтер)
    - [Свой процессор](#свой-процессор)
    - [Свой фильтр](#свой-фильтр)
  - [Исключения](#исключения)
  - [Потокобезопасность и временные переопределения](#потокобезопасность-и-временные-переопределения)
  - [Отличия от stdlib `logging`](#отличия-от-stdlib-logging)
  - [Структура проекта](#структура-проекта)
  - [Разработка](#разработка)
  - [Лицензия](#лицензия)

## Возможности

- **18 встроенных уровней** в стиле syslog + бизнес-уровни
  (`TRACE`, `SUCCESS`, `PERFORMANCE`, `EVENT`, `SECURITY`, `AUDIT`, …)
  и регистрация собственных.
- **Богатая модель записи**: `context`, `tags`, `sequence_id`, `host_name`,
  `process_id`, `thread_id`, `exception_info`.
- **Конвейер обработки**: глобальные и локальные процессоры → фильтры →
  обработчики с наследованием через `propagate`.
- **Обработчики**: поток, файл с периодическим flush, ротация по размеру или
  числу строк, ротация по времени, буферизованный поток, callback и no-op.
- **Форматтеры**: текстовый шаблон, JSON (orjson / msgspec / ujson / stdlib),
  regex-замена, «голое» сообщение и произвольная функция.
- **13 фильтров**: уровень, имя, regex, контекст, теги, исключения,
  rate limit, время, композиция, произвольный callable, кулдаун,
  сэмплирование и флаги.
- **Процессоры**: подстановка контекста в сообщение, маскирование
  чувствительных полей, преобразование полей контекста и callback-хуки.
- **Декораторы** для sync- и async-функций: `timed`, `retry`, `event`,
  `deprecated`.
- **Конфигурация**: код, YAML, JSON, горячая перезагрузка файла.
- **Контейнеры**: изоляция реестров логгеров, глобальных компонентов и
  значений по умолчанию.
- **Метрики и переключатели**: счётчики по уровням, включение/выключение
  логгера, обработчиков, фильтров и глобальных компонентов; временные
  переопределения.
- **Интеграция со stdlib `logging`** через `install_adapter()`.
- **Плагины**: декораторы регистрации и entry points.
- **Потокобезопасные менеджеры** на `RLock`; контекст хранится в
  `contextvars` и корректен в asyncio-задачах.

## Установка

```bash
pip install TurboPrint-logger

# YAML-конфигурация (PyYAML)
pip install "TurboPrint-logger[config]"

# опциональные JSON-энкодеры: orjson, msgspec, ujson
pip install "TurboPrint-logger[json]"
```

`JSONFormatter` выбирает энкодер автоматически в порядке:
`orjson` → `msgspec` → `ujson` → stdlib `json`.

Требуется Python 3.14+.

## Быстрый старт

Контейнер по умолчанию уже содержит цветной `StreamHandler` и уровень
`ERROR`, поэтому «из коробки» выводятся только записи уровня `ERROR` и выше.
Пример ниже очищает обработчики по умолчанию, задаёт свои и понижает порог
до `INFO`, чтобы показать больше сообщений.

```python
from turboprint_logger import get_logger
from turboprint_logger.core.levels import Level
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("app")

# Заменить обработчики контейнера по умолчанию своими
log.handlers.clear()
log.formatter.set(SimpleFormatter("${level_name} ${logger_name}: ${message}"))
log.handlers.add(StreamHandler())
log.level.set(Level.INFO)

log.info("server started", context={"port": 8080})
log.warning("cache miss", context={"key": "user:42"})
```

Вывод:

```text
INFO app: server started
WARNING app: cache miss
```

> `get_logger()` возвращает **кэшированный** экземпляр. Повторный вызов с
> другим `config` не переконфигурирует уже созданный логгер — используйте
> `logger.configure(config)` или `ConfigManager`.

## Уровни

Числовые значения уровней разнесены с шагом 10, чтобы оставлять место для
пользовательских уровней. Значения stdlib и TurboPrint **не совпадают**.

| Уровень       | Значение | Уровень     | Значение |
| ------------- | -------: | ----------- | -------: |
| `NOTSET`      |        0 | `WARNING`   |      100 |
| `TRACE`       |       10 | `SECURITY`  |      110 |
| `VERBOSE`     |       20 | `ERROR`     |      120 |
| `DEBUG`       |       30 | `AUDIT`     |      130 |
| `LOG`         |       40 | `CRITICAL`  |      140 |
| `INFO`        |       50 | `ALERT`     |      150 |
| `NOTICE`      |       60 | `FATAL`     |      160 |
| `SUCCESS`     |       70 | `EMERGENCY` |      170 |
| `PERFORMANCE` |       80 |             |          |
| `EVENT`       |       90 |             |          |

```python
from turboprint_logger.core.levels import Level

log.level.set(Level.INFO)    # пропускает INFO и выше
log.level.set(Level.DEBUG)   # пропускает DEBUG и выше

log.trace("trace")
log.verbose("verbose")
log.debug("debug")
log.info("info")
log.notice("notice")
log.success("success")
log.warning("warning")
log.error("error")
log.critical("critical")
log.security("security")
log.audit("audit")
```

`LevelManager.set()` принимает только `LevelType`. Строки и числа
(`"DEBUG"`, `30`) поддерживаются в `Config` и YAML/JSON-конфигурации — там
они нормализуются через `resolve_level()`.

Проверка порога без записи:

```python
if log.level.passed_level(Level.DEBUG):
    log.debug(f"state={expensive_state()}")
```

### Свои уровни

```python
from colorama import Fore
from turboprint_logger.core.levels import Level

Level.register("METRIC", 33, color=Fore.CYAN, emoji_alias="bar_chart")
log.log(Level.get_by_name("METRIC"), "latency=42ms")

Level.unregister("METRIC")          # по имени
Level.unregister(33)                # или по значению
```

Сигнатура:

```python
Level.register(
    name: str,
    value: int,
    color: str = Fore.RESET,
    emoji_alias: str | None = None,
) -> LevelType
```

`emoji_alias` — alias emoji без двоеточий (`"bar_chart"`, `"rocket"`).
Имя и значение не должны совпадать со стандартными или уже
зарегистрированными уровнями.

## Запись `Record`

Каждая запись — `dataclass(slots=True)` со следующими полями:

| Поле                                   | Назначение                                 |
| -------------------------------------- | ------------------------------------------ |
| `message`                              | строка                                     |
| `level`                                | `LevelType`                                |
| `logger`                               | логгер-источник                            |
| `sequence_id`                          | глобальный монотонный счётчик записей      |
| `logger_id`                            | идентификатор логгера                      |
| `file`, `function`, `line`             | место вызова                               |
| `date_time`                            | `datetime` в UTC                           |
| `context`                              | объединённый контекст логгера и `extra`    |
| `tags`                                 | множество тегов                            |
| `flags`                                | словарь флагов записи                      |
| `host_name`, `process_id`, `thread_id` | окружение записи                           |
| `exception_info`                       | `exc_info`-кортеж или `(None, None, None)` |

### Проверка уровня до построения записи

Уровень проверяется **до** построения `Record`, поэтому дорогое сообщение
можно не вычислять, если запись всё равно будет отфильтрована:

```python
if log.level.passed_level(Level.DEBUG):
    log.debug(f"state={expensive_state()}")
```

`message` должен быть строкой: ленивые callable-сообщения не поддерживаются
(см. [`ROADMAP.md`](ROADMAP.md)).

### Протокол `__log__`

Если значение в `extra` имеет метод `__log__()`, возвращающий `dict`, его
ключи добавляются в контекст с префиксом:

```python
class User:
    def __init__(self, user_id: int, name: str) -> None:
        self.user_id = user_id
        self.name = name

    def __log__(self) -> dict[str, object]:
        return {"id": self.user_id, "name": self.name}

log.info("login", context={"user": User(42, "alice")})
# context: {"user.id": 42, "user.name": "alice"}
```

Если `__log__()` вернёт не словарь или поднимет исключение, значение
пропускается, а диагностика пишется в `stderr`.

## Логгеры и менеджеры

```python
from turboprint_logger import get_container, get_logger
from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level

log = get_logger("api")

# Дочерний логгер: имя "api.http", записи propagate в "api"
container = get_container("worker")
http = get_logger("api.http", container=container)

# Клон с дополнительными тегами и контекстом (регистрируется в контейнере)
bound = log.clone("api.http")
bound.context.update(user_id=42, request_id="abc")
bound.tags.add("http")
bound.info("request received")

# Переконфигурация существующего логгера
log.configure(Config(level=Level.DEBUG))

# Сброс буферов обработчиков
log.flush()
```

| Менеджер     | Доступ           | Основные методы                                           |
| ------------ | ---------------- | --------------------------------------------------------- |
| `handlers`   | `log.handlers`   | `add`, `remove`, `clear`, `get`, `len`, `iter`, `[]`      |
| `filters`    | `log.filters`    | `add`, `remove`, `clear`, `get`, `len`, `iter`            |
| `processors` | `log.processors` | `add`, `remove`, `clear`, `get`, `len`, `iter`            |
| `context`    | `log.context`    | `update`, `get`, `clear`, `[key]`, `del`, `temporary`     |
| `tags`       | `log.tags`       | `add`, `get` (множество), `clear`, `temporary`            |
| `level`      | `log.level`      | `set`, `get`, `passed_level`, `temporary`                 |
| `formatter`  | `log.formatter`  | `set`, `get`, `temporary`                                 |
| `status`     | `log.status`     | `logger`, `handlers`, `filters`, `global_handlers`, …     |
| `flags`      | `log.flags`      | `update`, `get`, `clear`, `is_enabled`, `temporary`, `[]` |
| `metrics`    | `log.metrics`    | `items`, `get`, `total`, `reset`, `subtract`              |

Метрики считают **принятые** записи (после фильтров):

```python
log.metrics.items()             # {Level.INFO: 3, Level.WARNING: 1}
log.metrics.get()               # {50: 3, 100: 1} — по числовым значениям
log.metrics.total()
log.metrics.subtract(Level.INFO)
log.metrics.reset()
```

## Обработчики

| Обработчик                 | Назначение                               |
| -------------------------- | ---------------------------------------- |
| `StreamHandler`            | запись в поток (stdout/stderr)           |
| `FileHandler`              | запись в файл с периодическим flush      |
| `RotatingFileHandler`      | ротация по размеру и/или числу строк     |
| `TimedRotatingFileHandler` | ротация по времени                       |
| `BufferedStreamHandler`    | буферизация с flush по размеру и таймеру |
| `CallbackHandler`          | вызов пользовательской функции на запись |
| `NullHandler`              | приём записей без вывода (no-op)         |
| `RoutedHandler`            | маршрутизация записи по условию          |

```python
from turboprint_logger.handlers import (
    BufferedStreamHandler,
    CallbackHandler,
    FileHandler,
    NullHandler,
    RotatingFileHandler,
    RoutedHandler,
    StreamHandler,
    TimedRotatingFileHandler,
)

log.handlers.add(
    StreamHandler(),
    FileHandler("logs/app.log", flush_interval=2),
    RotatingFileHandler(
        "logs/rotating.log",
        max_bytes=10_000_000,
        backup_count=5,
        compress=True,
    ),
    TimedRotatingFileHandler(
        "logs/daily.log",
        when="MIDNIGHT",
        backup_count=7,
        compress=True,
    ),
    BufferedStreamHandler(buffer_size=1_000, flush_interval=5),
    CallbackHandler(lambda record: metrics.incr(record.level.name)),
    NullHandler(),
)
```

### Сигнатуры

```python
StreamHandler(
    stream=stdout,
    level=Level.NOTSET,
    formatter=None,
    filters=None,
)

FileHandler(
    file_path,
    level=Level.NOTSET,
    formatter=None,
    filters=None,
    *,
    separator="\n",
    buffer_size=None,
    flush_interval=60,
    encoding="utf-8",
    truncate_on_open=False,
)

RotatingFileHandler(
    file_path,
    level=Level.NOTSET,
    formatter=None,
    filters=None,
    *,
    separator="\n",
    buffer_size=None,
    encoding="utf-8",
    truncate_on_open=False,
    compress=True,
    max_bytes=None,       # требуется хотя бы одно из max_bytes / max_lines
    max_lines=None,
    backup_count=0,
)

TimedRotatingFileHandler(
    file_path,
    level=Level.NOTSET,
    formatter=None,
    filters=None,
    *,
    separator="\n",
    buffer_size=None,
    encoding="utf-8",
    truncate_on_open=False,
    compress=True,
    when="H",             # "S" | "M" | "H" | "D" | "MIDNIGHT" | "W"
    interval=1,
    backup_count=0,
)

BufferedStreamHandler(
    stream=stdout,
    buffer_size=1_000,
    flush_interval=60,
    level=Level.NOTSET,
    formatter=None,
    filters=None,
)

CallbackHandler(
    callback,             # Callable[[Record], None]
    *,
    on_close=None,        # Callable[[], None] | None
    level=Level.NOTSET,
    formatter=None,
    filters=None,
)

NullHandler(
    *,
    level=Level.NOTSET,
    formatter=None,
    filters=None,
)

RoutedHandler(
    routes,               # Iterable[tuple[Callable[[Record], bool], Handler]]
    *,
    default=None,         # Handler | None
    level=Level.NOTSET,
    formatter=None,
    filters=None,
)
```

Номер копии добавляется перед расширением: `app.log` → `app.1.log`,
`app.2.log`, … При `compress=True` копия сжимается в `app.1.log.gz`.
При `backup_count=0` старый файл удаляется без сохранения копий.

> `Handler` закрывается автоматически при сборке мусора (через
> `weakref.finalize`). Явное закрытие всех обработчиков логгера и контейнера
> доступно через `Logger.shutdown()` / `Container.shutdown()` (а также
> `Logger.flush()` / `Container.flush()` для сброса буферов).

## Форматтеры

| Форматтер           | Назначение                           |
| ------------------- | ------------------------------------ |
| `SimpleFormatter`   | текстовый шаблон `${field}`          |
| `JSONFormatter`     | JSON со всеми полями `Record`        |
| `RegexFormatter`    | regex-замена в тексте сообщения      |
| `PlainFormatter`    | только текст сообщения (без шаблона) |
| `CallableFormatter` | произвольная функция `Record -> str` |

```python
from turboprint_logger.formatters import (
    CallableFormatter,
    JSONFormatter,
    PlainFormatter,
    RegexFormatter,
    SimpleFormatter,
)

log.formatter.set(SimpleFormatter(
    "${level_name} ${logger_name}: ${message} "
    "ctx=${context} tags=${tags}",
    colored=True,
))

log.formatter.set(JSONFormatter(
    include=["message", "level_name", "context", "tags", "sequence_id"],
    rename={"level_name": "level"},
    sort_keys=True,
))

log.formatter.set(RegexFormatter(r"\b\d{16}\b", "<card-number>"))

log.formatter.set(PlainFormatter())
log.formatter.set(CallableFormatter(lambda r: f"[{r.level.name}] {r.message}"))
```

### Поля шаблона `SimpleFormatter`

`message`, `level`, `level_name`, `level_value`, `level_emoji`, `logger`,
`logger_name`, `date`, `time`, `datetime`, `sequence_id`, `logger_id`,
`context`, `tags`, `flags`, `file`, `function`, `line`.

```python
SimpleFormatter(
    template="[${date} ${time}] ${logger_name} | ${level_name}: ${message}",
    date_format=None,       # strftime-формат даты
    time_format=None,       # strftime-формат времени
    *,
    colored=False,          # окрашивать строку цветом уровня
)
```

`JSONFormatter`:

```python
JSONFormatter(
    *,
    include: list[str] | None = None,
    exclude: list[str] | None = None,
    rename: dict[str, str] | None = None,
    sort_keys: bool = False,
)
```

`RegexFormatter` применяет `pattern.sub(replacement, message)` **только к
тексту сообщения**:

```python
RegexFormatter(pattern: str | re.Pattern[str], replacement: str = "", flags: int = 0)
```

`PlainFormatter` и `CallableFormatter`:

```python
PlainFormatter()

CallableFormatter(
    fn,                                 # Callable[[Record], str]
    *,
    on_error=None,                      # Callable[[Record, BaseException], str] | None
)
```

`PlainFormatter` возвращает текст сообщения без шаблона. `CallableFormatter`
при ошибке функции возвращает `"<formatter_error: ...>"`, пишет диагностику
в `stderr` и, если задан `on_error`, сначала пробует его.

## Фильтры

| Фильтр            | Назначение                                                              |
| ----------------- | ----------------------------------------------------------------------- |
| `LevelFilter`     | порог, верхняя граница или список разрешённых уровней                   |
| `NameFilter`      | имя логгера: `exact` / `startswith` / `endswith` / `contains` / `regex` |
| `RegexFilter`     | regex по полю записи или ключу контекста                                |
| `ContextFilter`   | условия по ключам контекста (значение, callable или regex)              |
| `TagFilter`       | наличие/отсутствие тегов                                                |
| `ExceptionFilter` | тип исключения (include/exclude)                                        |
| `RateLimitFilter` | token bucket с ключом по логгеру/уровню/файлу                           |
| `TimeFilter`      | временное окно (UTC, поддерживает окно через полночь)                   |
| `CompositeFilter` | логическая композиция `all` / `any`                                     |
| `CallableFilter`  | произвольный предикат `Record -> bool`                                  |
| `CooldownFilter`  | не чаще одного раза в `cooldown` секунд для ключа                       |
| `SamplingFilter`  | пропускает примерно долю записей (вероятностное сэмплирование)          |
| `FlagFilter`      | условия по флагам записи (включён/выключен)                             |

```python
from turboprint_logger.filters import (
    CallableFilter,
    CooldownFilter,
    CompositeFilter,
    ContextFilter,
    FlagFilter,
    LevelFilter,
    NameFilter,
    RateLimitFilter,
    RegexFilter,
    SamplingFilter,
    TagFilter,
)

log.filters.add(CompositeFilter(
    NameFilter("api", mode="startswith"),
    RateLimitFilter(rate=100, per=60, burst=200, key="logger_name"),
    all_filters=True,
))

log.filters.add(LevelFilter(level=Level.INFO, max_level=Level.ERROR))
log.filters.add(RegexFilter(r"timeout", field="message"))
log.filters.add(ContextFilter(env="production", user_id=lambda v: v is not None))
log.filters.add(TagFilter(include=["security"], exclude=[]))
log.filters.add(CallableFilter(lambda r: r.context.get("env") != "test"))
```

Сигнатуры:

```python
LevelFilter(level=None, max_level=None, allowed_levels=None)
NameFilter(pattern, mode, *, ignorecase=True)   # mode обязателен
RegexFilter(pattern, field="message", *, ignorecase=True)
ContextFilter(*, match_all=True, **conditions)
TagFilter(*, include, exclude, match_all=True)
ExceptionFilter(exception_types=None, *, include=True)
RateLimitFilter(rate, per=1.0, burst=None, key=None)
TimeFilter(start=None, end=None)
CompositeFilter(*filters, all_filters=True)
CallableFilter(fn, *, on_error="pass")          # "pass" | "drop" | "raise"
CooldownFilter(cooldown: float, *, key: str | Callable[[Record], str] | None = None)
SamplingFilter(rate: float)
FlagFilter(*, enabled=None, disabled=None, match_all=True)
```

`RateLimitFilter.key` принимает `"logger_name"`, `"level"`, `"file"` или
произвольную строку-ключ (тогда все записи делят один bucket).

`RegexFilter.field` принимает `message`, `level_name`, `logger_name`,
`file`, `function`, `line` или имя ключа контекста.

`CallableFilter.on_error` определяет поведение при исключении в предикате:
`"pass"` — пропустить запись, `"drop"` — отбросить, `"raise"` — пробросить.

`CooldownFilter(cooldown, *, key=None)` — пропускает не чаще одного раза в
`cooldown` секунд для каждого ключа. `key` может быть `None` (глобальный
кулдаун), `"message"`, `"level_name"`, `"logger_name"`, `"file"`,
`"function"`, `"line"` или `Callable[[Record], str]`.

`SamplingFilter(rate)` — пропускает примерно долю `rate` записей
(`random.random() < rate`). При `rate=1.0` пропускает все записи, при
`rate≈0` — блокирует почти все.

## Процессоры

Процессоры выполняются **дважды**: `start()` слева направо и `end()` справа
налево, на копиях записи. Возврат `None` из любого метода отбрасывает запись.

| Процессор                 | Назначение                                              |
| ------------------------- | ------------------------------------------------------- |
| `MessageContextProcessor` | подставляет `${key}` из контекста в сообщение           |
| `SecurityProcessor`       | маскирует значения в `context` по чувствительным ключам |
| `FieldsProcessor`         | преобразует `context` (rename → remove → add)           |
| `CallbackProcessor`       | пользовательские хуки `on_start` / `on_end`             |

```python
from turboprint_logger.processors import (
    CallbackProcessor,
    FieldsProcessor,
    MessageContextProcessor,
    SecurityProcessor,
)

log.processors.add(
    MessageContextProcessor(service="billing"),
    SecurityProcessor(
        sensitive_patterns=[r"password$", r"token$", r"secret$"],
        mask_char="*",
    ),
    FieldsProcessor(
        rename={"trace_id": "trace"},
        remove=["internal_id"],
        add={"env": "production"},
    ),
    CallbackProcessor(
        on_start=lambda r: r,  # наблюдательный хук
        on_end=lambda r: r,
    ),
)

log.context.update(user="alice")
log.info("user=${user} via ${service}")
# -> "user=alice via billing"
```

`SecurityProcessor` по умолчанию использует набор шаблонов:
`api_key`, `api_secret`, `access_token`, `refresh_token`, `client_secret`,
`client_id`, `password`, `secret`, `token` (без учёта регистра).

> Маскируются значения в `context` и `tags` (рекурсивно для
> `dict`/`list`/`tuple`/`set`). Текст сообщения-строки пока не
> редактируется — см. [`ROADMAP.md`](ROADMAP.md).

## Декораторы

Все декораторы поддерживают sync- и async-функции и принимают логгер
экземпляром или по имени.

```python
from turboprint_logger.core.levels import Level
from turboprint_logger.decorators import deprecated, event, retry, timed

@timed(log, level=Level.PERFORMANCE)
def fetch() -> None: ...

@retry(max_attempts=3, delay=1.0, backoff=2.0, logger=log)
def unstable() -> None: ...

@event(log, entry_message="calling ${function}(${args})")
def handle(payload: dict) -> None: ...

@deprecated(message="use ${function}_v2", logger=log)
def old_api() -> None: ...
```

> Обратите внимание на порядок аргументов: у `retry` первый позиционный —
> `max_attempts`; у `timed` и `event` логгер можно передать первым
> позиционным аргументом; у `deprecated` первый позиционный — `message`,
> а логгер передаётся как `logger=`.

Сигнатуры:

```python
timed(
    logger=None,
    level=Level.EVENT,
    message="${function} executed in ${duration}s",
    duration_round=3,
)

retry(
    max_attempts=3,
    delay=1.0,
    backoff=2.0,
    exceptions=(Exception,),
    logger=None,
    success_level=Level.SUCCESS,
    success_message="${function} succeeded after ${attempt} attempt",
    warning_level=Level.WARNING,
    warning_message="Attempt ${attempt} for ${function} failed[${exception_type}]: ${exception}",
    error_level=Level.ERROR,
    error_message="Function ${function} failed after ${attempt} attempt",
)

event(
    logger=None,
    level=Level.EVENT,
    error_level=Level.ERROR,
    arg_parser=repr,
    *,
    entry_message="Calling ${function}(${args})",
    exit_message="${function} returned ${result} in ${duration}s",
    exc_message="${function} raised ${exception} in ${duration}s",
    **default_context,
)

deprecated(
    message="The ${function} function has been deprecated and will be removed in a future release.",
    logger=None,
    level=Level.WARNING,
)
```

`retry` после исчерпания попыток поднимает
`RetryLimitExceededError` (наследник `TurboPrintException`), сохраняя
исходное исключение в `__cause__`. Если `last_exc` отсутствует —
`UnknownRetryError`.

## Конфигурация

### Через код

```python
from turboprint_logger import get_logger
from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

config = Config(
    level=Level.DEBUG,
    formatter=SimpleFormatter("${level_name}: ${message}"),
    handlers=[StreamHandler()],
    propagate=False,
    context={"env": "production"},
    tags={"api"},
)

log = get_logger("app", config=config)
```

`Config` — `dataclass(slots=True)` с полями:

```python
Config(
    level: LevelType | None = None,
    formatter: Formatter | None = None,
    processors: list[Processor] | None = None,
    handlers: list[Handler] | None = None,
    filters: list[Filter] | None = None,
    propagate: bool | None = None,
    status: bool | None = None,
    context: dict[str, Any] | None = None,
    tags: set[str] | None = None,
    flags: dict[str, bool] | None = None,
)
```

`None` означает «не трогать текущее значение». `Config.status` — мастер-
переключатель логгера (`StatusManager.logger`). Значение `level` может быть
`LevelType`, строкой или числом — оно нормализуется через `resolve_level()`.

### YAML / JSON

Требуется `pip install "TurboPrint-logger[config]"` для YAML. JSON
поддерживается стандартной библиотекой.

```yaml
loggers:
  root:
    level: INFO
    handlers:
      - name: StreamHandler
        kwargs:
          formatter:
            name: SimpleFormatter
            kwargs:
              template: "${level_name} ${logger_name}: ${message}"
              colored: true

  app.services:
    level: DEBUG
    propagate: false
    handlers:
      - name: RotatingFileHandler
        kwargs:
          file_path: logs/services.log
          max_bytes: 10000000
          backup_count: 5
          compress: true
    filters:
      - name: RateLimitFilter
        kwargs: { rate: 500, per: 60 }
    processors:
      - name: SecurityProcessor
        kwargs:
          sensitive_patterns: ["password$", "token$"]
    context: { env: production }
    tags: [services]
    flags: { feature_x: true, verbose_sql: false }
```

Поддерживаемые ключи логгера: `level`, `formatter`, `handlers`, `filters`,
`processors`, `propagate`, `status`, `context`, `tags`, `flags`.

Компонент задаётся либо строкой (`name: StreamHandler`), либо объектом
`{name, kwargs}`. В `kwargs` handler-а можно вложенно указать `formatter` и
`filters`. Для фильтров значения `level`, `max_level`, `allowed_levels`
нормализуются в `LevelType`.

### Применение и автоперезагрузка

```python
from turboprint_logger.managers import ConfigManager

cfg = ConfigManager()                 # по умолчанию — default-контейнер
# cfg = ConfigManager(container=my_container)

# Разобрать и применить
cfg.load_file("logging.yaml")

# Только разобрать
data = cfg.parse_file("logging.json")
cfg.apply(data, merge=False)

# Горячая перезагрузка при изменении файла
cfg.enable_auto_reload("logging.yaml", interval=2.0)
# ...
cfg.disable_auto_reload()
```

- `load_file(path, *, merge=False)` — разбирает и применяет.
- `parse_file(path)` — только разбирает и валидирует структуру
  (лимит 10 МиБ, UTF-8).
- `apply(config, *, merge=False)` — применяет словарь.
- `enable_auto_reload(path, *, interval=1.0, load_initial=True)` — следит за
  `mtime` и размером файла в фоновом потоке.
- `disable_auto_reload(*, timeout=2.0)` — останавливает наблюдатель.
- `is_auto_reload_enabled()` — проверка состояния.
- `register_parser(extension, parser)` — свой парсер формата.
- `register_factory(kind, factory)` — своя фабрика компонентов
  (`formatter`, `filter`, `handler`, `processor`).

При `merge=False` соответствующие коллекции логгера очищаются перед
применением. Ошибки конфигурации поднимаются как наследники
`TurboPrintException` (`ConfigParserError`, `ConfigSpecError`,
`ConfigReloadError`, `ConfigWatchAlreadyRunningError`).

## Контейнеры и глобальные компоненты

Контейнер изолирует реестр логгеров, глобальные компоненты и значения по
умолчанию. Прямое создание `Container()` запрещено — используйте
`Container.get_container()`.

```python
from turboprint_logger import get_container, get_logger
from turboprint_logger.core.config import Config
from turboprint_logger.core.levels import Level
from turboprint_logger.processors import SecurityProcessor

container = get_container("worker")

# Значения по умолчанию для префикса имён
container.set_default_config_for("app", Config(level=Level.DEBUG))

log = get_logger("app.jobs", container=container)

# Глобальные компоненты применяются ко всем логгерам контейнера
container.globals.processors.add(SecurityProcessor())
container.globals.filters.add(...)
container.globals.handlers.add(...)

# Метрики и сброс буферов
container.get_metrics()   # {logger_name: {Level.INFO: 3, ...}}
container.flush()
```

Порядок конвейера:

1. глобальные процессоры и фильтры — один раз на запись;
2. локальные процессоры и фильтры, поднимаясь по цепочке родителей;
3. инкремент метрик;
4. глобальные обработчики — один раз;
5. собственные обработчики и `propagate` к родителям.

### Значения по умолчанию

`container.defaults` — полноценный набор менеджеров (`level`, `formatter`,
`handlers`, `filters`, `processors`, `context`, `tags`, `flags`). Они
применяются **только к тем полям `Config`, которые не заданы явно** при
создании логгера.

```python
from turboprint_logger import get_container
from turboprint_logger.core.levels import Level

container = get_container("worker")
container.defaults.level.set(Level.WARNING)
container.defaults.tags.add("worker")
```

**Default-контейнер** уже содержит `StreamHandler` с цветным
`SimpleFormatter` и уровень `ERROR`, поэтому `get_logger("app")` по
умолчанию что-то выводит. Именованные контейнеры создаются с пустыми
значениями по умолчанию.

## Интеграция со стандартным `logging`

```python
import logging

from turboprint_logger.integrations.logging import install_adapter

install_adapter()  # добавляет LoggingAdapter на root stdlib-логгер

logging.getLogger("third.party").warning("legacy message")
```

`install_adapter(level=logging.NOTSET)` идемпотентен для одного и того же
уровня. Сообщения stdlib-логгеров направляются в TurboPrint-логгер с тем же
именем, поэтому конфигурация подхватывается через `Logger.get_logger(name)`.

Явное соответствие уровней:

| stdlib               | TurboPrint       |
| -------------------- | ---------------- |
| `NOTSET`             | `Level.NOTSET`   |
| `DEBUG`              | `Level.DEBUG`    |
| `INFO`               | `Level.INFO`     |
| `WARNING` / `WARN`   | `Level.WARNING`  |
| `ERROR`              | `Level.ERROR`    |
| `CRITICAL` / `FATAL` | `Level.CRITICAL` |

Если числовой уровень не найден в таблице, адаптер сначала ищет
зарегистрированный TurboPrint-уровень с таким же значением, затем берёт
ближайший меньший stdlib-уровень. `exc_info` и пользовательские поля из
`extra` переносятся в контекст записи; ключи `tags`, `context` и `extra`
трактуются как одноимённые аргументы логгера.

## Плагины

Встроенные компоненты регистрируются автоматически из `__all__` пакетов
`handlers`, `filters`, `formatters`, `processors`.

```python
from turboprint_logger.core.plugins import register_handler
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Handler

@register_handler("my-handler")
class MyHandler(Handler):
    def emit(self, record: Record) -> None:
        ...

    def close(self) -> None:
        ...
```

Доступные декораторы: `register_handler`, `register_filter`,
`register_formatter`, `register_processor`. Зарегистрированные имена
используются в конфигурации (`name: my-handler`).

Плагины также можно распространять через entry points:

```toml
[project.entry-points."turboprint_logger.handlers"]
my_handler = "my_package.handlers:MyHandler"

[project.entry-points."turboprint_logger.filters"]
my_filter = "my_package.filters:MyFilter"

[project.entry-points."turboprint_logger.formatters"]
my_formatter = "my_package.formatters:MyFormatter"

[project.entry-points."turboprint_logger.processors"]
my_processor = "my_package.processors:MyProcessor"
```

Загрузка:

```python
from turboprint_logger.core.plugins import load_entry_points

loaded = load_entry_points(silent=True)  # {group: [names]}
```

При `silent=False` ошибки загрузки и конфликты имён поднимаются как
исключения.

## Свои компоненты

Любой компонент — подкласс интерфейса из `turboprint_logger.interfaces`
(`Handler`, `Formatter`, `Processor`, `Filter`). Зарегистрируйте его
декоратором `@register_*` из `turboprint_logger.core.plugins`, чтобы
ссылаться по имени в конфигурации.

### Свой обработчик

```python
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.plugins import register_handler
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter, Formatter, Handler


@register_handler("json-lines")
class JsonLinesHandler(Handler):
    __slots__ = ("_file",)

    def __init__(
        self,
        file_path: str,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
    ) -> None:
        super().__init__(level, formatter, filters)
        self._file = open(file_path, "a", encoding="utf-8")  # noqa: SIM115

    def emit(self, record: Record) -> None:
        formatter = self.formatter or record.logger.formatter.get()
        self._file.write(formatter.format(record) + "\n")

    def close(self) -> None:
        self._file.close()
```

### Свой форматтер

```python
from turboprint_logger.core.plugins import register_formatter
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter


@register_formatter("kv")
class KeyValueFormatter(Formatter):
    __slots__ = ()

    def format(self, record: Record) -> str:
        fields = {"level": record.level.name, "logger": record.logger.name}
        fields.update(record.context)
        return " ".join(f"{key}={value!r}" for key, value in fields.items())
```

### Свой процессор

`start()` вызывается слева направо, `end()` — справа налево. Возврат `None`
из `start()` отбрасывает запись; из полей `Record` изменяемы только
`message`, `level`, `context`, `tags`, `flags`, `exception_info`.

```python
from turboprint_logger.core.plugins import register_processor
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Processor


@register_processor("trace-id")
class TraceIdProcessor(Processor):
    __slots__ = ("trace_id",)

    def __init__(self, trace_id: str = "n/a") -> None:
        self.trace_id = trace_id

    def start(self, record: Record) -> Record | None:
        record.context.setdefault("trace_id", self.trace_id)
        return record
```

### Свой фильтр

```python
from turboprint_logger.core.plugins import register_filter
from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter


@register_filter("slow-only")
class SlowOnlyFilter(Filter):
    __slots__ = ("threshold",)

    def __init__(self, threshold: float) -> None:
        self.threshold = threshold

    def filter(self, record: Record) -> bool:
        return float(record.context.get("duration", 0.0)) >= self.threshold
```

Зарегистрированные имена (`json-lines`, `kv`, `trace-id`, `slow-only`)
доступны в YAML/JSON-конфигурации: `name: json-lines`, `name: kv` и т. д.

## Исключения

Базовое исключение — `TurboPrintException` (`turboprint_logger.exceptions`).
Специализированные классы сгруппированы по подсистемам:

| Модуль                  | Примеры                                                     |
| ----------------------- | ----------------------------------------------------------- |
| `exceptions.core`       | `PluginNotFoundError`, `LevelValueAlreadyExistsError`       |
| `exceptions.handlers`   | `FileOpenError`, `FileWriteError`, `InvalidStreamError`     |
| `exceptions.filters`    | `InvalidFilterModeError`, `InvalidRateLimitError`           |
| `exceptions.formatters` | ошибки форматирования                                       |
| `exceptions.decorators` | `RetryLimitExceededError`, `UnknownRetryError`              |
| `exceptions.managers`   | `ConfigParserError`, `ConfigSpecError`, `ConfigReloadError` |
| `exceptions.interfaces` | `InterfaceMethodNotImplementedError`                        |
| `exceptions.processors` | ошибки процессоров                                          |
| `exceptions.utils`      | `InvalidLevelNameError`                                     |

Ошибки внутри `emit()` обработчиков не роняют приложение: pipeline
перехватывает их и пишет в `stderr` с именем класса ошибки и обработчика.
Ошибки процессоров и фильтров, наоборот, пробрасываются вызывающему коду —
их следует обрабатывать внутри собственных реализаций.

## Потокобезопасность и временные переопределения

Коллекции-менеджеры (`handlers`, `filters`, `processors`, `tags`), а также
`level`, `formatter` и компоненты `status` используют `RLock` и
потокобезопасный контекстный менеджер `temporary()`. Контекст
(`log.context`) хранится в `contextvars` и поэтому изолирован между
потоками и asyncio-задачами.

```python
with log.level.temporary(Level.DEBUG):
    log.debug("видно только в этом блоке")

with log.context.temporary(request_id="abc", replace=False):
    log.info("с request_id")

with log.tags.temporary("debug", replace=False):
    log.info("с тегом debug")

with log.status.handlers.temporary(status=False):
    log.info("не попадёт в обработчики")

with log.status.logger.temporary(status=False):
    log.info("логгер полностью выключен")
```

- Для коллекций `replace=True` (по умолчанию) заменяет набор, а
  `replace=False` — добавляет к текущему.
- Для `context` `replace=False` (по умолчанию) сливает словари,
  `replace=True` — заменяет полностью.
- Для `status` обязателен ключевой аргумент `status`.
- Для `level`/`formatter` передаётся один позиционный элемент.

## Отличия от stdlib `logging`

|                       | stdlib `logging`         | TurboPrint-logger                                |
| --------------------- | ------------------------ | ------------------------------------------------ |
| Модель записи         | `LogRecord` + `extra`    | `Record` с `context`, `tags`, `sequence_id`      |
| Уровни                | 6                        | 18 + пользовательские                            |
| Процессоры            | нет (только `Filter`)    | двусторонние `start` / `end`                     |
| Конфигурация          | `dictConfig` / файлы     | код, YAML, JSON, автоперезагрузка                |
| Плагины               | entry points             | entry points + декораторы `@register_*`          |
| Маскирование секретов | вручную                  | `SecurityProcessor` из коробки                   |
| Ленивые сообщения     | через `%`-форматирование | проверка уровня до построения `Record`           |
| Метрики               | нет                      | счётчики по уровням на логгер и контейнер        |
| Переключатели         | `disabled`               | отдельно логгер / handlers / filters / global    |
| Контекст              | нет                      | `contextvars`, изоляция потоков и задач          |
| Контейнеры            | иерархия по имени        | изолированные контейнеры + глобальные компоненты |

## Структура проекта

```text
.
├── CHANGELOG.md
├── LICENSE
├── README.md
├── ROADMAP.md
├── noxfile.py
├── pyproject.toml
└── src/
    └── turboprint_logger/
        ├── __init__.py
        ├── py.typed
        ├── core/                       # Config, Container, Logger, Level, Record, pipeline, plugins
        │   ├── __init__.py
        │   ├── config.py
        │   ├── container.py
        │   ├── levels.py
        │   ├── plugins.py
        │   ├── record.py
        │   └── logger/
        │       ├── __init__.py
        │       ├── _typing.py
        │       ├── base.py
        │       ├── introspection.py
        │       ├── levels.py
        │       ├── lifecycle.py
        │       ├── managers.py
        │       └── processing.py
        ├── decorators/                 # timed, retry, event, deprecated
        │   ├── __init__.py
        │   ├── _callables.py
        │   ├── deprecated.py
        │   ├── event.py
        │   ├── retry.py
        │   └── timed.py
        ├── exceptions/                 # иерархия исключений по подсистемам
        │   ├── __init__.py
        │   ├── base.py
        │   ├── core/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   ├── config.py
        │   │   ├── container.py
        │   │   ├── levels.py
        │   │   ├── plugins.py
        │   │   ├── record.py
        │   │   └── logger/
        │   │       ├── __init__.py
        │   │       ├── base.py
        │   │       ├── introspection.py
        │   │       ├── levels.py
        │   │       └── managers.py
        │   ├── decorators/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   ├── deprecated.py
        │   │   ├── event.py
        │   │   ├── retry.py
        │   │   └── timed.py
        │   ├── filters/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   ├── callable.py
        │   │   ├── composite.py
        │   │   ├── context.py
        │   │   ├── cooldown.py
        │   │   ├── exception.py
        │   │   ├── flag.py
        │   │   ├── level.py
        │   │   ├── name.py
        │   │   ├── rate_limit.py
        │   │   ├── regex.py
        │   │   ├── sampling.py
        │   │   ├── tag.py
        │   │   └── time.py
        │   ├── formatters/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   ├── callable.py
        │   │   ├── json.py
        │   │   ├── plain.py
        │   │   ├── regex.py
        │   │   └── simple.py
        │   ├── handlers/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   ├── buffered_stream.py
        │   │   ├── callback.py
        │   │   ├── file.py
        │   │   ├── null.py
        │   │   ├── rotating_file.py
        │   │   ├── routed.py
        │   │   ├── stream.py
        │   │   └── timed_rotating_file.py
        │   ├── integrations/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   └── logging.py
        │   ├── interfaces/
        │   │   ├── __init__.py
        │   │   └── base.py
        │   ├── managers/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   ├── collections.py
        │   │   ├── config.py
        │   │   ├── context.py
        │   │   ├── filters.py
        │   │   ├── flags.py
        │   │   ├── formatter.py
        │   │   ├── handlers.py
        │   │   ├── level.py
        │   │   ├── locale.py
        │   │   ├── metrics.py
        │   │   ├── processors.py
        │   │   ├── status.py
        │   │   └── tags.py
        │   ├── processors/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   ├── callback.py
        │   │   ├── fields.py
        │   │   ├── message_context.py
        │   │   └── security.py
        │   └── utils/
        │       ├── __init__.py
        │       ├── base.py
        │       ├── normalizers.py
        │       ├── reserved.py
        │       └── std.py
        ├── filters/                    # 13 встроенных фильтров
        │   ├── __init__.py
        │   ├── attribute.py
        │   ├── callable.py
        │   ├── composite.py
        │   ├── context.py
        │   ├── cooldown.py
        │   ├── exception.py
        │   ├── flag.py
        │   ├── level.py
        │   ├── name.py
        │   ├── rate_limit.py
        │   ├── regex.py
        │   ├── sampling.py
        │   ├── tag.py
        │   └── time.py
        ├── formatters/                 # Simple, JSON, Regex, Plain, Callable
        │   ├── __init__.py
        │   ├── callable.py
        │   ├── json.py
        │   ├── plain.py
        │   ├── regex.py
        │   └── simple.py
        ├── handlers/                   # Stream, File, Rotating, TimedRotating, Buffered, Callback, Null, Routed
        │   ├── __init__.py
        │   ├── buffered_stream.py
        │   ├── callback.py
        │   ├── file.py
        │   ├── null.py
        │   ├── rotating_file.py
        │   ├── routed.py
        │   ├── stream.py
        │   └── timed_rotating_file.py
        ├── integrations/               # мост к stdlib logging
        │   ├── __init__.py
        │   └── logging.py
        ├── interfaces/                 # Handler, Filter, Formatter, Processor
        │   ├── __init__.py
        │   ├── filter.py
        │   ├── formatter.py
        │   ├── handler.py
        │   └── processor.py
        ├── managers/                   # менеджеры состояния, конфигурация, метрики, locale
        │   ├── __init__.py
        │   ├── _mixins.py
        │   ├── collections.py
        │   ├── config.py
        │   ├── context.py
        │   ├── filters.py
        │   ├── flags.py
        │   ├── formatter.py
        │   ├── handlers.py
        │   ├── level.py
        │   ├── locale.py
        │   ├── metrics.py
        │   ├── processors.py
        │   ├── status.py
        │   └── tags.py
        ├── processors/                 # MessageContext, Security, Fields, Callback
        │   ├── __init__.py
        │   ├── callback.py
        │   ├── fields.py
        │   ├── message_context.py
        │   └── security.py
        └── utils/                      # нормализаторы и служебные утилиты
            ├── __init__.py
            ├── normalizers.py
            ├── reserved.py
            └── std.py
```

## Разработка

Проект использует [uv](https://docs.astral.sh/uv/) и
[nox](https://nox.thea.codes/).

```bash
# Установить все группы зависимостей
uv sync --all-groups

# Тесты (pytest, Python 3.14+)
uv run nox -s tests

# Линтеры и типы
uv run nox -s lints

# Форматирование (с исправлением)
uv run nox -s formats

# Проверка форматирования без изменений
uv run nox -s check_format

# Проверка безопасности
uv run nox -s security

# Сборка
uv run nox -s builds

# Документация (требует каталог docs/)
uv run nox -s docs

# Быстрый smoke-тест одним файлом
uv run python test.py
```

Перед коммитом:

```bash
uv run ruff check
uv run ruff format --check
uv run ty check
uv run pytest
```

## Лицензия

MIT. Условия распространения — в соответствии с полем `license` в
[`pyproject.toml`](pyproject.toml).
