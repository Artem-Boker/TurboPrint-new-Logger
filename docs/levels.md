# Уровни

| Уровень     | Значение | Уровень   | Значение |
| ----------- | -------: | --------- | -------: |
| NOTSET      |        0 | WARNING   |      100 |
| TRACE       |       10 | SECURITY  |      110 |
| VERBOSE     |       20 | ERROR     |      120 |
| DEBUG       |       30 | AUDIT     |      130 |
| LOG         |       40 | CRITICAL  |      140 |
| INFO        |       50 | ALERT     |      150 |
| NOTICE      |       60 | FATAL     |      160 |
| SUCCESS     |       70 | EMERGENCY |      170 |
| PERFORMANCE |       80 |           |          |
| EVENT       |       90 |           |          |

Прямые методы есть у `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`; остальные
вызываются через `log.log(Level.X, "...")`. Метод `log` принимает только объект
уровня, строка `"INFO"` вызовет `AttributeError`.

## Порог

```python
from turboprint_logger import Level

log.level.set(Level.DEBUG)
log.level.get()
log.level.passed_level(Level.INFO)        # True

with log.level.temporary(Level.TRACE):
    log.log(Level.TRACE, "детали")
```

`temporary` меняет уровень для всех потоков и держит блокировку до выхода из блока:
другие потоки, пишущие в этот логгер, будут ждать.

## Свои уровни

```python
payment = Level.register("PAYMENT", 125, emoji_alias="money_bag")
log.log(payment, "Платёж принят")

Level.get_by_name("payment")
Level.get_by_value(125)
Level.standard_levels()
Level.custom_levels()
Level.unregister("PAYMENT")   # True
```

Имя и значение должны быть уникальными, значение — неотрицательным. Цвет задаётся
аргументом `color` (ANSI-код, например `colorama.Fore.GREEN`).
