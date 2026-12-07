# Декораторы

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

## Что логирует

| Декоратор     | Что логирует                                                             |
| ------------- | ------------------------------------------------------------------------ |
| `@timed`      | время выполнения (уровень `EVENT`)                                       |
| `@retry`      | попытки, успех и итоговую ошибку; повторяет с экспоненциальной задержкой |
| `@event`      | вход, выход с результатом и исключения                                   |
| `@deprecated` | предупреждение при каждом вызове                                         |

## Общие свойства

- Работают с обычными и `async`-функциями.
- Параметр `logger` принимает имя логгера или объект `Logger`.
- Сообщения настраиваются шаблонами (`${function}`, `${duration}` и т. д.).

## Внимание к уровням

Сообщения `@timed` и `@event` идут на уровне `EVENT` (90), `@retry` — на
`SUCCESS` (70), `WARNING` (100) и `ERROR` (120). При высоком пороге логгера
часть сообщений не будет видна:

```python
log.level.set(Level.TRACE)   # чтобы видеть всё
```

## Пример с параметрами

```python
@timed(logger="app", template="Функция ${function} заняла ${duration}")
def heavy_task() -> None: ...

@event(logger="app")
async def handle(req):            # async тоже работает
    ...
```
