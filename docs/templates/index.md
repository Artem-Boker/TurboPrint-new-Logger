# Шаблоны

Готовые каркасы для расширения библиотеки.

## Interfaces

Базовые интерфейсы пакета — от них наследуются все встроенные компоненты:

- [Форматтеры](templates/interfaces/formatters.md) — `Formatter`
- [Фильтры](templates/interfaces/filters.md) — `Filter`
- [Процессоры](templates/interfaces/processors.md) — `Processor`
- [Обработчики](templates/interfaces/handlers.md) — `Handler`, `AsyncHandler`

## Managers

Внутренние менеджеры логгера — если нужно понять или повторить их поведение:

- [Интерфейс](templates/managers/interface.md) — миксины `CollectionMixin`, `ItemMixin`, `TemporaryMixin`
- [Коллекции](templates/managers/collections.md) — обработчики, фильтры, процессоры, теги
- [Единичные значения](templates/managers/only.md) — уровень, форматтер, контекст, флаги
- [Status](templates/managers/status.md) — переключатели включённости
