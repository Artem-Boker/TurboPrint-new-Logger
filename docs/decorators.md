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

Все поддерживают `async`. Скобки обязательны. `logger` — имя или объект `Logger`
(по умолчанию `root`, контейнер `default`).

| Декоратор    | Уровни по умолчанию                      | Шаблоны сообщений                                  |
| ------------ | ---------------------------------------- | -------------------------------------------------- |
| `timed`      | `EVENT`                                  | `message`; `${function}`, `${duration}`            |
| `event`      | `EVENT`, ошибки — `ERROR`                | `entry_message`, `exit_message`, `exc_message`     |
| `retry`      | `WARNING`, `SUCCESS`, `ERROR`            | `warning_message`, `success_message`, `error_message` |
| `deprecated` | `WARNING`                                | `message`; `${function}`                           |

- `timed`: есть `duration_round=3`.
- `event`: `arg_parser=repr` форматирует аргументы. Аргументы и результат попадают
  в лог целиком, поэтому не применяйте к функциям с секретами.
- `retry`: задержка `delay * backoff ** (n - 1)`. После последней неудачи
  выбрасывается `RetryLimitExceededError`, исходное исключение — в `__cause__`.
  Успех логируется, только если понадобилось больше одной попытки.
