# CLI

```bash
pip install "TurboPrint-logger[cli]"
```

Команды `turboprint` и `tp` равнозначны; работает и `python -m turboprint_logger`.

| Команда                          | Что делает                               |
| -------------------------------- | ---------------------------------------- |
| `tp version`                     | версии библиотеки и CLI                  |
| `tp demo levels [--columns N]`   | таблица стандартных уровней              |
| `tp demo processing`             | порядок обработки записи                 |
| `tp demo processing --update-record` | то же с изменением записи процессорами |
| `tp config …`                    | заглушки                                 |
| `tp watch [--depth N] [--all]`   | дерево зависимостей пакета               |

Заглушки (`diff`, `doctor`, `format`, `generate`, `inspect`, `lint`, `merge`,
`migrate`, `plugins`, `show`, `tree`, `validate`) печатают `to be continued...`.

## watch

```bash
tp watch                 # зависимости с версиями, глубина 3
tp watch --depth 1       # только прямые
tp watch --all           # также extras и необязательные пакеты
```

Команда читает метаданные установленного пакета и показывает состояние на момент
запуска; за изменениями не следит.
