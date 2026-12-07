# Уровни

## Встроенные уровни

| Уровень     | Значение | Уровень   | Значение |
| ----------- | -------: | --------- | -------: |
| NOTSET      |        0 | SECURITY  |      110 |
| TRACE       |       10 | ERROR     |      120 |
| VERBOSE     |       20 | AUDIT     |      130 |
| DEBUG       |       30 | CRITICAL  |      140 |
| LOG         |       40 | ALERT     |      150 |
| INFO        |       50 | FATAL     |      160 |
| NOTICE      |       60 | EMERGENCY |      170 |
| SUCCESS     |       70 |           |          |
| PERFORMANCE |       80 |           |          |
| EVENT       |       90 |           |          |
| WARNING     |      100 |           |          |

У каждого уровня есть эмодзи и цвет (используются в выводе по умолчанию).

Посмотреть таблицу уровней в терминале:

```bash
turboprint levels            # 3 столбца по умолчанию
turboprint levels --columns 2
```

## Методы-сокращения

Часть уровней имеет прямой метод:

| Метод                | Уровень                    |
| -------------------- | -------------------------- |
| `log.debug(msg)`     | DEBUG                      |
| `log.info(msg)`      | INFO                       |
| `log.warning(msg)`   | WARNING                    |
| `log.error(msg)`     | ERROR                      |
| `log.critical(msg)`  | CRITICAL                   |
| `log.exception(msg)` | ERROR + текущее исключение |

Остальные — через универсальный вызов:

```python
log.log(Level.SUCCESS, "Миграция завершена")
log.log(Level.TRACE, "детали")
```

## Порог уровня

Записи ниже порога логгера отбрасываются. Управление:

```python
from turboprint_logger import Level

log.level.set(Level.DEBUG)      # установить
log.level.get()                  # текущий уровень
log.level.temporary(Level.TRACE):  # временно, для уровня логгера
    ...

log.level.passed_level(Level.INFO)  # проходит ли уровень порог
```

## Собственные уровни

```python
payment = Level.register("PAYMENT", 125, emoji_alias="money_bag")
log.log(payment, "Платёж принят")

Level.get_by_name("payment")   # LevelType
Level.unregister("PAYMENT")    # True, если удалён
```

Имя и значение не должны совпадать со стандартными или уже зарегистрированными
уровнями, иначе будет выброшено исключение.

## Уровни в фильтрах и обработчиках

Уровень можно задать не только логгеру, но и отдельному обработчику
(`StreamHandler(level=Level.INFO)`) или фильтру (`LevelFilter(level=...)`) —
см. [Обработчики](handlers.md) и [Фильтры](filters.md).
