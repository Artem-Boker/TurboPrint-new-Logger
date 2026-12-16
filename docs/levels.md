# Уровни

| Значение | Уровень     | Значение | Уровень   |
| -------: | ----------- | -------: | --------- |
|        0 | NOTSET      |      100 | FAIL      |
|       10 | TRACE       |      110 | WARNING   |
|       20 | VERBOSE     |      120 | SECURITY  |
|       30 | DEBUG       |      130 | ERROR     |
|       40 | LOG         |      140 | AUDIT     |
|       50 | INFO        |      150 | CRITICAL  |
|       60 | NOTICE      |      160 | ALERT     |
|       70 | SUCCESS     |      170 | FATAL     |
|       80 | PERFORMANCE |      180 | EMERGENCY |
|       90 | EVENT       |          |           |

Отдельные методы есть у `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. Остальные
уровни вызываются через `log.log`:

```python
from turboprint_logger import Level

log.log(Level.SECURITY, "Неудачный вход")
```

`log.log` принимает только объект уровня: строка `"INFO"` вызовет `AttributeError`.

## Порог

```python
log.level.set(Level.DEBUG)
log.level.get()
log.level.passed_level(Level.INFO)     # True

with log.level.temporary(Level.TRACE):
    log.log(Level.TRACE, "подробности")
```

`temporary` действует на все потоки: пока блок не завершён, другие потоки, пишущие
в этот логгер, ждут.

## Свои уровни

```python
from colorama import Fore

payment = Level.register("PAYMENT", 125, color=Fore.GREEN, emoji_alias="money_bag")
log.log(payment, "Платёж принят")

Level.get_by_name("payment")     # LevelType или None
Level.get_by_value(125)
Level.standard_levels()
Level.custom_levels()
Level.unregister("PAYMENT")      # True; стандартные уровни удалить нельзя
```

Имя и значение должны быть уникальными, значение — неотрицательным. Имя приводится
к верхнему регистру.

У `LevelType` есть свойства `name`, `value`, `color`, `emoji`.
