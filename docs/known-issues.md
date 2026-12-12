# Известные проблемы

Проверено на коде 0.4.1.

| Проблема                                                            | Что делать                               |
| ------------------------------------------------------------------- | ---------------------------------------- |
| `TimestampProcessor` всегда падает с `RecordMutationError`          | использовать `${datetime}`               |
| `status.filters` / `global_filters` выключены — записи отбрасываются | вызывать `filters.clear()`              |
| Родители логгеров берутся из контейнера `default`                   | задавать уровень явно                    |
| `install_adapter` только считает метрики                            | свой `logging.Handler`                   |
| `SecurityProcessor` не маскирует сообщение                          | передавать секреты только через `context` |
| `context` и `flags` в JSON — строки                                 | `CallbackFormatter`                      |
| `SimpleFormatter` не выводит traceback                              | [свой форматтер](formatters.md#вывод-traceback) |
| `context`/`flags` логгера не видны в новых потоках                  | задавать в самом потоке                  |
| `temporary` у уровня, тегов и коллекций блокирует другие потоки     | не использовать в многопоточном коде     |
| `None` из `Processor.start` не отбрасывает запись                   | использовать фильтр                      |
| `RoutedHandler` игнорирует `level`/`filters` вложенных обработчиков | проверять в условии маршрута             |
| `TimedRotatingFileHandler` не учитывает `interval`                  | —                                        |
| `ConfigManager` не закрывает заменённые обработчики                 | перед `load_file` вызвать у них `close()` |
| `backup_count=0` удаляет лог при ротации                            | задавать `backup_count >= 1`             |
