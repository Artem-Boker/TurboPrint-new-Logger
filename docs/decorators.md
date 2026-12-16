# Декораторы

```python
from turboprint_logger.decorators import deprecated, event, retry, timed


@timed(logger="app")
def build() -> None: ...


@retry(max_attempts=3, delay=0.5, backoff=2.0, exceptions=(OSError,), logger="app")
def fetch() -> str:
    return "ok"


@event(logger="app", service="math")
def add(a: int, b: int) -> int:
    return a + b


@deprecated(logger="app")
def old_api() -> None: ...
```

Все работают с обычными и `async`-функциями. Скобки обязательны. `logger` — имя в
контейнере `default` или объект `Logger`; без него — `root`. Логгер по имени
создаётся в момент декорирования.

Напоминание: уровень `EVENT` (90) выше `INFO`, поэтому виден при настройках по
умолчанию.

## timed

`level=EVENT`, `message="${function} executed in ${duration}s"`,
`duration_round=3`. Время пишется и при исключении.

## event

Пишет вход, выход и исключение (оно пробрасывается дальше).

| Параметр        | По умолчанию                                        |
| --------------- | --------------------------------------------------- |
| `level`         | `EVENT`                                             |
| `error_level`   | `ERROR`                                             |
| `arg_parser`    | `repr` — для аргументов                             |
| `entry_message` | `Calling ${function}(${args})`                      |
| `exit_message`  | `${function} returned ${result} in ${duration}s`    |
| `exc_message`   | `${function} raised ${exception} in ${duration}s`   |

Остальные именованные аргументы попадают в `context` (кроме `level`, `message`,
`tags`).

> Аргументы и результат пишутся целиком, и `SecurityProcessor` не замаскирует их в
> строках. Не применяйте к функциям с секретами.

## retry

| Параметр       | По умолчанию   |
| -------------- | -------------- |
| `max_attempts` | `3`            |
| `delay`        | `1.0` с        |
| `backoff`      | `2.0`          |
| `exceptions`   | `(Exception,)` |

Пауза после попытки `n` равна `delay * backoff ** (n - 1)`. Неудачная попытка
пишется на `warning_level`, успех после повторов — на `success_level`, окончательный
провал — на `error_level`; тексты задаются `warning_message`, `success_message`,
`error_message`.

После последней неудачи выбрасывается `RetryLimitExceededError`, исходное
исключение — в `__cause__`:

```python
from turboprint_logger.exceptions.decorators import RetryLimitExceededError


@retry(max_attempts=2, delay=0, logger="app")
def broken() -> None:
    raise OSError("нет связи")


try:
    broken()
except RetryLimitExceededError as exc:
    print(exc.__cause__)
```

## deprecated

`message`, `level=WARNING`. Предупреждение пишется при **каждом** вызове.
