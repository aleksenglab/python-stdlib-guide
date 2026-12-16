# 📚 Python Stdlib Guide — справочник по основным модулям Python

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Dependencies](https://img.shields.io/badge/dependencies-stdlib%20only-brightgreen)

**🌐 Живой навигатор (GitHub Pages): https://aleksenglab.github.io/python-stdlib-guide/**

Практический справочник на русском по **основным модулям стандартной библиотеки Python**: рабочие примеры с подробными комментариями, которые можно запускать, копировать в свои проекты и менять под себя.

> [!IMPORTANT]
> **Это не полная документация по Python и не все модули стандартной библиотеки.**
> Здесь сознательно собраны только самые используемые модули — те, которые нужны в повседневной работе. Редкие и узкие модули сюда не входят. Если нужен полный список — см. официальную документацию: [docs.python.org](https://docs.python.org/3/library/).

## Что внутри

| Файл | Тема |
|---|---|
| [syntax_basics.py](examples/syntax_basics.py) | Базовый синтаксис: переменные, типы, строки, коллекции, условия, циклы, функции, исключения, итераторы |
| [oop.py](examples/oop.py) | Объектно-ориентированное программирование: классы, наследование, декораторы, `dataclasses`, абстрактные классы, протоколы |
| [math_numbers.py](examples/math_numbers.py) | Математика и числа: `math`, `statistics`, `decimal`, `fractions` и работа с числами |
| [text_datetime_formats.py](examples/text_datetime_formats.py) | Текст, дата и время, форматы: `re`, `string`, `datetime`, `time`, `json`, `csv`, `xml` |
| [json_formats.py](examples/json_formats.py) | JSON: `dump`/`load`, JSON Lines (NDJSON), обработка ошибок, `Decimal` |
| [containers.py](examples/containers.py) | Контейнеры и итераторы: `collections`, `itertools`, `functools`, `dataclasses`, `heapq` |
| [database_sqlite.py](examples/database_sqlite.py) | Базы данных: `sqlite3` — таблицы, запросы, транзакции, параметризация |
| [network_stdlib.py](examples/network_stdlib.py) | Сеть: сокеты TCP/UDP, HTTP-сервер и клиент, `urllib`, электронная почта |
| [concurrency_web.py](examples/concurrency_web.py) | Многопоточность и процессы: `threading`, `multiprocessing`, `concurrent.futures`, `asyncio`, подпроцессы, тесты, логирование |
| [serialization_hash.py](examples/serialization_hash.py) | Сериализация, хеши и архивы: `pickle`, `shelve`, `hashlib`, `hmac`, `zipfile`, `tarfile`, сжатие |
| [debugging_tools.py](examples/debugging_tools.py) | Отладка и интроспекция: `pprint`, `inspect`, `traceback`, `pdb`, `timeit`, профилирование |
| [dev_tools.py](examples/dev_tools.py) | Инструменты разработчика: конфиги (`configparser`, `tomllib`), `importlib`, виртуальные окружения, сравнение текстов |
| [gui_tkinter.py](examples/gui_tkinter.py) | GUI на `tkinter`: виджеты, меню, таблицы, канва, диалоги — небольшое демо-приложение |
| [stdlib_navigator.html](stdlib_navigator.html) | HTML-навигатор по всем примерам (см. ниже) |

## HTML-навигатор

Файл [stdlib_navigator.html](stdlib_navigator.html) — тот же справочник в виде одной веб-страницы: структура «категория → файл → раздел», поиск, подсветка синтаксиса, копирование готового кода.

На самом GitHub клик по файлу покажет его код — это нормально: готовая страница открывается по ссылке GitHub Pages выше, либо скачай файл (`git clone` или кнопка Raw → Save) и открой локально в браузере. Каждый раздел в навигаторе — самодостаточный скрипт: импорты и зависимости уже включены, можно скопировать и запустить.

## 📸 Скриншоты

HTML-навигатор — категории, файлы и разделы с поиском:

![HTML-навигатор: категории, файлы и разделы](screenshots/html-navigator.png)

Открытый раздел — полный код с подсветкой, номерами строк и кнопками «Открыть файл» / «Копировать код»:

![Открытый раздел с подсветкой кода](screenshots/html-code.png)

## Быстрый старт

Требования:

- **Python 3.11 или новее** (в примерах используется `tomllib`, он появился в 3.11; проверялось на 3.12.8)
- Сторонние библиотеки **не нужны** — все примеры только на стандартной библиотеке

Запуск:

```bash
git clone https://github.com/<твой-username>/python-stdlib-guide.git
cd python-stdlib-guide/examples

python syntax_basics.py   # базовый синтаксис
python oop.py             # классы и ООП
python containers.py      # коллекции и итераторы
# ... любой другой файл по теме
```

Каждый `.py` файл — самостоятельная демо-программа: запускаешь файл целиком и смотришь вывод по разделам. Исключение — [gui_tkinter.py](examples/gui_tkinter.py): он открывает окно приложения (в Linux может понадобиться пакет `python3-tk`, например `sudo apt install python3-tk`).

## Структура репозитория

```
python-stdlib-guide/
├── README.md                  # этот файл
├── LICENSE                    # лицензия MIT
├── stdlib_navigator.html      # навигатор по всем примерам
├── index.html                 # редирект на навигатор (для GitHub Pages)
├── .github/workflows/pages.yml  # деплой навигатора на GitHub Pages
├── screenshots/               # скриншоты для этого README
├── examples/                  # все примеры (13 файлов)
│   ├── syntax_basics.py       # основы синтаксиса
│   ├── oop.py                 # ООП
│   ├── math_numbers.py        # математика и числа
│   ├── text_datetime_formats.py  # текст, дата, форматы
│   ├── json_formats.py        # JSON и JSON Lines
│   ├── containers.py          # контейнеры и итераторы
│   ├── database_sqlite.py     # SQLite
│   ├── network_stdlib.py      # сеть
│   ├── concurrency_web.py     # потоки, процессы, асинхронность
│   ├── serialization_hash.py  # сериализация, хеши, архивы
│   ├── debugging_tools.py     # отладка и интроспекция
│   ├── dev_tools.py           # инструменты разработчика
│   └── gui_tkinter.py         # GUI на tkinter
├── .gitignore
└── .gitattributes
```

## Проверка примеров

Все файлы из репозитория компилируются и запускаются (проверено на Python 3.12.8): 12 консольных примеров завершаются с кодом 0, пример с Tkinter открывает окно. Каждый раздел в HTML-навигаторе также проверен как отдельный запускаемый скрипт.

## Чего здесь нет

- Не все модули стандартной библиотеки — только основные (см. дисклеймер в начале)
- Внешних библиотек (`requests`, `pandas` и т.п.) — репозиторий принципиально только про stdlib
- Разделов про веб-фреймворки, Телеграм-ботов и прочие внешние технологии

## 🇬🇧 In short

A Russian-language, hands-on guide to the **most commonly used modules of Python's standard library** — not an exhaustive reference. Thirteen standalone, runnable example files with detailed comments, plus a single-file HTML navigator with syntax highlighting and copy-paste-ready snippets. Standard library only, Python 3.11+.

## Лицензия

[MIT](LICENSE) — делай с примерами всё, что хочешь.
