# Исключения

Базовый класс — `turboprint_logger.exceptions.base.TurboPrintException`.

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions.base import TurboPrintException

try:
    get_logger("__main__")
except TurboPrintException as exc:
    print(type(exc).__name__, exc)
```

Ошибки настройки (неверное имя, параметр, уровень, конфиг) выбрасываются сразу.
Ошибки во время обработки записи не прерывают программу и выводятся в `stderr`.

| Модуль `turboprint_logger.exceptions.…` | Примеры                                          |
| --------------------------------------- | ------------------------------------------------ |
| `core`                                  | `InvalidLevelError`, `RecordMutationError`, `PluginNotFoundError` |
| `utils`                                 | `InvalidLoggerNameError`, `InvalidContextKeyError` |
| `handlers`                              | `FileOpenError`, `InvalidBufferSizeError`, `FileHandlerConfigError` |
| `managers`                              | `ConfigParserError`, `ConfigSpecError`           |
| `decorators`                            | `RetryLimitExceededError`                        |
| `base`                                  | `LibraryImportError`                             |
