# -*- coding: utf-8 -*-
"""
====================================================================
ИНСТРУМЕНТЫ РАЗРАБОТЧИКА В PYTHON — ПОДРОБНЫЙ РАЗБОР
====================================================================

14 модулей стандартной библиотеки:

  1.  configparser  — INI-файлы (конфиги)
  2.  tomllib       — TOML-файлы (pyproject.toml, 3.11+)
  3.  typing        — аннотации типов (подробно!)
  4.  contextlib    — контекстные менеджеры (свои with, suppress, ...)
  5.  uuid          — уникальные идентификаторы (UUID1/3/4/5)
  6.  difflib       — сравнение текстов (diff, similarity)
  7.  textwrap      — форматирование текста (обёртка, отступы)
  8.  shlex         — разбор shell-команд (безопасно)
  9.  ipaddress     — работа с IP-адресами и сетями
  10. unicodedata   — Unicode-свойства (нормализация, категории)
  11. venv          — виртуальные окружения (кратко, CLI)
  12. importlib     — динамический импорт
  13. atexit        — cleanup при выходе
  14. webbrowser    — открыть URL в браузере

Для каждой функции: ЧТО делает, ЗАЧЕМ нужна, КОГДА применять.

Запуск:
    python dev_tools.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------

import configparser
# configparser — парсинг и запись INI-файлов.
# Формат: секции [section], ключи key = value.

import tomllib
# tomllib — чтение TOML-файлов (Python 3.11+).
# TOML — стандарт для pyproject.toml, Cargo.toml, Pipfile.
# ВАЖНО: только ЧТЕНИЕ. Для записи — tomli-w (сторонний) или
#          ручная сериализация. В Python < 3.11 — tomli (pip install).

from typing import (
    Optional, Union, Any, NoReturn, Never, Final,
    List, Dict, Tuple, Set, FrozenSet, Callable, Sequence, Mapping, Iterable,
    TypeVar, Generic, TypeAlias, NewType, Literal, TypedDict,
    Protocol, runtime_checkable, Type, cast, get_type_hints,
    overload, Annotated, ParamSpec, Concatenate,
)
# typing — аннотации типов для статической проверки (mypy, pyright).
# Не влияет на выполнение (кроме introspection).

from contextlib import (
    contextmanager, asynccontextmanager,
    suppress, redirect_stdout, redirect_stderr,
    nullcontext, closing, ExitStack, AsyncExitStack,
    chdir, ExitStack as ExitStack2,
)
# contextlib — утилиты для контекстных менеджеров.
# Позволяют писать свои with, подавлять исключения,
# перенаправлять вывод, комбинировать несколько контекстов.

import uuid
# uuid — уникальные идентификаторы (UUID).
# 4 версии: 1 (время+MAC), 3 (MD5), 4 (случайный), 5 (SHA1).

import difflib
# difflib — сравнение последовательностей (текстов).
# Unified diff, get_close_matches (fuzzy search), ratio (сходство).

import textwrap
# textwrap — форматирование текста: обёртка по ширине,
# отступы, выравнивание, сокращение.

import shlex
# shlex — лексический разбор shell-команд (как argv).
# Удобно для безопасного разбора/сборки команд.

import ipaddress
# ipaddress — работа с IPv4/IPv6 адресами и сетями.
# Валидация, CIDR, диапазоны, интерфейсы.

import unicodedata
# unicodedata — Unicode-свойства символов: категории,
# нормализация (NFC/NFD/NFKC/NFKD), имена.

import venv
# venv — создание виртуальных окружений программно.
# Обычно используется через CLI: python -m venv .venv.

import importlib
import importlib.util  # нужен для importlib.util.find_spec() ниже
# importlib — динамический импорт модулей, интроспекция,
# перезагрузка.

import atexit
# atexit — регистрация функций для вызова при выходе.
# Полезно для cleanup: закрытие файлов, снятие блокировок.

import webbrowser
# webbrowser — открыть URL в системном браузере.

import sys
# sys — для sys.version_info (проверка версии), sys.stdout.

import io
# io — для StringIO в демо.

import tempfile
import os
from pathlib import Path
# Для работы с временными файлами в демо.

import json
# Для сериализации в демо (например, JSON из configparser).


# =====================================================================
# РАЗДЕЛ 1. CONFIGPARSER — INI-ФАЙЛЫ
# =====================================================================

def demo_configparser() -> None:
    """
    configparser — работа с INI-файлами.

    ФОРМАТ INI:
        [section1]
        key1 = value1
        key2 = value2

        [section2]
        key = value ; комментарий
        # тоже комментарий

    ЗАЧЕМ:
      - Простые конфиги приложений.
      - Формат, понятный человеку (редактируется в блокноте).
      - Настройки, которые не требуют сложной структуры.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Простые конфиги (секции + пары ключ-значение).
      - Совместимость с существующими INI-файлами.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Вложенные структуры (списки, списки списков) —
        JSON или TOML.
      - Типизированные значения — TOML (int, bool, date).
      - Строгая схема — pydantic / TOML + dataclasses.

    ВАЖНО:
      - Все значения — строки. int/bool нужно парсить вручную
        (или использовать getint/getboolean).
      - INI не имеет стандарта — разные диалекты.
        configparser поддерживает основные.
    """
    print("\n" + "=" * 60)
    print("1. CONFIGPARSER")
    print("=" * 60)

    # -------------------------------------------------------------
    # СОЗДАНИЕ ПАРСЕРА
    # -------------------------------------------------------------
    # ConfigParser() — стандартный парсер.
    # Параметры:
    #   interpolation — способ подстановки переменных (BasicInterpolation).
    #   delimiters — разделители ключ-значение ('=', ':').
    #   comment_prefixes — символы комментариев ('#', ';').
    #   allow_no_value — разрешить ключи без значений.
    #
    # Альтернативы:
    #   RawConfigParser — без интерполяции (безопаснее для значений с %).
    #   ExtendedInterpolation — ${section:key}.

    config = configparser.ConfigParser()

    # -------------------------------------------------------------
    # ЗАПИСЬ (из кода)
    # -------------------------------------------------------------
    # ВАЖНО: присваивание через config['section'] = {...} —
    # самый простой способ.
    config["database"] = {
        "host": "localhost",
        "port": "5432",
        "user": "admin",
        "password": "secret",
    }
    config["app"] = {
        "debug": "true",
        "log_level": "INFO",
        "name": "MyApp",
    }
    config["paths"] = {
        "data_dir": "/var/data",
        "log_file": "/var/log/app.log",
    }

    # -------------------------------------------------------------
    # ЗАПИСЬ В ФАЙЛ
    # -------------------------------------------------------------
    # .write(file) — записать в открытый текстовый файл.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "config.ini"

        with open(path, "w", encoding="utf-8") as f:
            config.write(f)

        print(f"  записан {path.name}:")
        print(path.read_text(encoding="utf-8"))

        # -------------------------------------------------------------
        # ЧТЕНИЕ
        # -------------------------------------------------------------
        # .read(filename) — прочитать файл.
        # .read_string(string) — прочитать строку.
        # .read_dict(dict) — из словаря (например, os.environ).
        config2 = configparser.ConfigParser()
        config2.read(path, encoding="utf-8")

        # Секции: config.sections() — список.
        print(f"  секции: {config2.sections()}")

        # Доступ: config[section][key] — как dict.
        print(f"  config['database']['host'] = {config2['database']['host']!r}")
        print(f"  config['app']['name']      = {config2['app']['name']!r}")

        # .get(section, key, fallback=None) — с дефолтом.
        # fallback — значение, если ключа нет.
        print(f"  get с fallback: {config2.get('database', 'missing', fallback='—')!r}")

        # -------------------------------------------------------------
        # ТИПИЗИРОВАННОЕ ЧТЕНИЕ
        # -------------------------------------------------------------
        # .getint / .getfloat / .getboolean — приводят к типу.
        # ВАЖНО: в файле всё строки. Эти методы парсят.
        print(f"\n  getint('port'):     {config2.getint('database', 'port')!r}  (int)")
        print(f"  getboolean('debug'): {config2.getboolean('app', 'debug')!r}  (bool)")

        # Для float — getfloat.

        # -------------------------------------------------------------
        # ИНТЕРПОЛЯЦИЯ
        # -------------------------------------------------------------
        # BasicInterpolation: %(name)s подставляется из [DEFAULT].
        # Классическое применение: общие настройки в [DEFAULT].
        config3 = configparser.ConfigParser()
        config3["DEFAULT"] = {
            "base_dir": "/var/app",
            "log_dir": "%(base_dir)s/logs",      # использует base_dir
            "data_dir": "%(base_dir)s/data",
        }
        config3["dev"] = {
            "debug": "true",
        }
        print(f"\n  интерполяция:")
        print(f"    dev.log_dir = {config3['dev']['log_dir']!r}")
        print(f"    dev.data_dir = {config3['dev']['data_dir']!r}")

        # ВАЖНО: % в обычных значениях (например, URL-encoded)
        # ломает интерполяцию. Используйте %% или RawConfigParser.
        config_raw = configparser.RawConfigParser()
        config_raw["url"] = {"encoded": "hello%20world"}
        print(f"  RawConfigParser: {config_raw['url']['encoded']!r}  (без интерполяции)")

        # -------------------------------------------------------------
        # ИЗМЕНЕНИЕ И УДАЛЕНИЕ
        # -------------------------------------------------------------
        config2["database"]["port"] = "5433"
        config2["new_section"] = {"key": "value"}

        # Удаление секции/ключа.
        config2.remove_option("database", "password")   # удалить ключ.
        # config2.remove_section("paths")                # удалить секцию.

        # Проверки:
        print(f"\n  has_section('database') = {config2.has_section('database')}")
        print(f"  has_option('database', 'host') = {config2.has_option('database', 'host')}")
        print(f"  has_option('database', 'password') = {config2.has_option('database', 'password')}")

        # -------------------------------------------------------------
        # ИЗ DICT / В DICT
        # -------------------------------------------------------------
        # read_dict — загрузить из словаря (например, os.environ).
        # _asdict() — превратить в словарь словарей (приватный API,
        #             но часто используется).
        as_dict = {section: dict(config2[section]) for section in config2.sections()}
        print(f"\n  в dict: {json.dumps(as_dict, ensure_ascii=False)}")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. ВСЕ ЗНАЧЕНИЯ — СТРОКИ. Для int/bool — getint/getboolean.
    2. % в значениях ломает интерполяцию — используйте %% или
       RawConfigParser.
    3. Нет стандарта INI — разные диалекты (секции [x], ключи =/:/).
    4. Вложенных структур нет — для них JSON/TOML.
    5. Пароль в plain text — НЕ храните секреты в конфиге!
       Используйте переменные окружения или секреты.
""")


# =====================================================================
# РАЗДЕЛ 2. TOMLLIB — TOML-ФАЙЛЫ
# =====================================================================

def demo_tomllib() -> None:
    """
    tomllib — чтение TOML-файлов (Python 3.11+).

    TOML — «Tom's Obvious Minimal Language». Стандарт для:
      - pyproject.toml (PEP 518/621) — конфиг Python-проектов.
      - Cargo.toml (Rust).
      - Pipfile (pipenv).
      - Многие конфиги современных инструментов.

    ЧЕМ ЛУЧШЕ INI:
      - Типизированные значения (int, float, bool, date).
      - Вложенные структуры (таблицы, массивы таблиц).
      - Стандартизирован (TOML 1.0).

    ЧЕМ ЛУЧШЕ JSON:
      - Комментарии.
      - Понятнее человеку (без скобок и кавычек).
      - Multi-line строки.

    ВАЖНО:
      - tomllib — ТОЛЬКО ЧТЕНИЕ. Для записи — tomli-w (pip),
        или ручная сериализация.
      - В Python < 3.11 — pip install tomli (API такой же).
      - Полностью соответствует спецификации TOML 1.0.
    """
    print("\n" + "=" * 60)
    print("2. TOMLLIB")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРИМЕР TOML-ФАЙЛА (pyproject.toml-подобный)
    # -------------------------------------------------------------
    toml_content = """
# Комментарии — как в INI.
# Это pyproject.toml-подобный пример.

[project]
name = "my-app"
version = "1.0.0"
description = "Пример приложения"
requires-python = ">=3.11"
dependencies = [
    "requests>=2.28",
    "click>=8.0",
]

[project.optional-dependencies]
dev = ["pytest>=7.0", "mypy>=1.0"]

[tool.black]
line-length = 100
target-version = ["py311"]

[tool.pytest.ini_options]
minversion = "7.0"
addopts = "-ra -q"

# Вложенные таблицы:
[tool.myapp]
debug = true
max_retries = 3
timeout = 1.5
tags = ["web", "cli"]

[tool.myapp.database]
host = "localhost"
port = 5432

# Массив таблиц (список словарей):
[[tool.myapp.handlers]]
name = "console"
level = "INFO"

[[tool.myapp.handlers]]
name = "file"
path = "/var/log/app.log"
level = "WARNING"
"""

    # -------------------------------------------------------------
    # ЧТЕНИЕ: loads / load
    # -------------------------------------------------------------
    # tomllib.loads(s) — из строки (str).
    # tomllib.load(fp) — из файла (открытого в БИНАРНОМ режиме 'rb'!).
    #
    # ВАЖНО: load() требует бинарный режим, не текстовый!
    # (TOML-парсер работает с байтами).

    data = tomllib.loads(toml_content)
    print("  распарсенный TOML:")
    print(f"    project.name = {data['project']['name']!r}")
    print(f"    project.version = {data['project']['version']!r}")
    print(f"    project.dependencies = {data['project']['dependencies']}")

    # -------------------------------------------------------------
    # ТИПЫ ДАННЫХ
    # -------------------------------------------------------------
    # TOML автоматически определяет типы:
    print("\n  типы данных:")
    print(f"    debug (bool)          = {data['tool']['myapp']['debug']!r} "
          f"({type(data['tool']['myapp']['debug']).__name__})")
    print(f"    max_retries (int)     = {data['tool']['myapp']['max_retries']!r}")
    print(f"    timeout (float)       = {data['tool']['myapp']['timeout']!r}")
    print(f"    tags (list of str)    = {data['tool']['myapp']['tags']!r}")

    # Вложенные таблицы — как вложенные dict:
    print(f"    database.host         = {data['tool']['myapp']['database']['host']!r}")
    print(f"    database.port         = {data['tool']['myapp']['database']['port']!r}")

    # Массив таблиц — список словарей:
    print(f"\n    handlers:")
    for h in data['tool']['myapp']['handlers']:
        print(f"      {h}")

    # -------------------------------------------------------------
    # ДРУГИЕ ТИПЫ TOML
    # -------------------------------------------------------------
    # TOML поддерживает:
    #   - строки (basic "...", literal '...', multiline """...""")
    #   - int (с подчёркиваниями 1_000_000, hex 0xff, bin 0b101, oct 0o755)
    #   - float (inf, nan, экспонента 1e-3)
    #   - bool (true/false)
    #   - даты/время (RFC 3339): 2026-12-15, 14:30:45, 2026-12-15T14:30:45Z
    #   - массивы [1, 2, 3], смешанные (с 1.0)
    #   - inline-таблицы {a = 1, b = 2}
    other_types = """
int_dec = 1_000_000
int_hex = 0xff
int_bin = 0b1010
float_exp = 1.5e3
date_simple = 2026-12-15
time_only = 14:30:45
datetime_utc = 2026-12-15T14:30:45Z
multiline = \"\"\"
строка 1
строка 2
\"\"\"
literal = 'не обрабатывает \\n'
"""
    parsed = tomllib.loads(other_types)
    print("\n  разные типы TOML:")
    for key, value in parsed.items():
        print(f"    {key:15} = {value!r} ({type(value).__name__})")

    # -------------------------------------------------------------
    # ЧТЕНИЕ ИЗ ФАЙЛА
    # -------------------------------------------------------------
    # ВАЖНО: файл открывается в БИНАРНОМ режиме!
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "pyproject.toml"
        path.write_text(toml_content, encoding="utf-8")

        with open(path, "rb") as f:
            data_from_file = tomllib.load(f)

        print(f"\n  из файла: name={data_from_file['project']['name']!r}")

    # -------------------------------------------------------------
    # ЗАПИСЬ
    # -------------------------------------------------------------
    # tomllib НЕ умеет писать! Для записи:
    #   1. pip install tomli-w  (простая библиотека).
    #   2. Ручная сериализация (f-строки) для простых случаев.
    #   3. json.dump не подойдёт (JSON ≠ TOML).
    print("\n  tomllib — только ЧТЕНИЕ.")
    print("  Для записи: pip install tomli-w")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. tomllib — только ЧТЕНИЕ (Python 3.11+). Для записи — tomli-w.
    2. load(fp) требует БИНАРНЫЙ режим ('rb'), не текстовый!
    3. TOML типизирован — int/bool/date парсятся автоматически.
    4. Идеален для pyproject.toml, конфигов современных инструментов.
    5. Комментарии (#) — как в INI.
    6. Вложенные таблицы [a.b.c] и массивы таблиц [[a.b]].
""")


# =====================================================================
# РАЗДЕЛ 3. TYPING — АННОТАЦИИ ТИПОВ (ПОДРОБНО!)
# =====================================================================

def demo_typing() -> None:
    """
    typing — аннотации типов.

    ЗАЧЕМ:
      - mypy/pyright проверяют типы СТАТИЧЕСКИ (до запуска).
      - IDE (PyCharm, VS Code) даёт автодополнение, ошибки.
      - Документация: сразу видно, что принимает/возвращает функция.
      - Рефакторинг: переименование/замена безопаснее.

    ВАЖНО:
      - Аннотации НЕ проверяются в рантайме (кроме явных вызовов
        get_type_hints()).
      - Аннотации хранятся в __annotations__.
      - Проверка типов — задача mypy/pyright, не Python.
      - С Python 3.9+ можно писать list[int] вместо List[int].
      - С Python 3.10+ можно писать int | None вместо Optional[int].

    ПРАВИЛА:
      - Аннотируйте публичные API (функции, классы).
      - Не аннотируйте всё подряд (это не Java).
      - Используйте mypy/pyright в CI — тогда аннотации работают.
    """
    print("\n" + "=" * 60)
    print("3. TYPING — АННОТАЦИИ ТИПОВ")
    print("=" * 60)

    # -------------------------------------------------------------
    # БАЗОВЫЕ АННОТАЦИИ
    # -------------------------------------------------------------
    # Простая функция с аннотациями.
    def greet(name: str, age: int) -> str:
        return f"Привет, {name}! Тебе {age} лет."

    print(f"  greet('Иван', 30) = {greet('Иван', 30)!r}")

    # Аннотации хранятся в __annotations__:
    print(f"  __annotations__ = {greet.__annotations__}")

    # ВАЖНО: аннотации НЕ проверяются в рантайме.
    # greet("Иван", "тридцать") выполнится и вернёт "...тридцать лет."
    # Это задача mypy.
    print(f"  greet('Иван', 'тридцать') = {greet('Иван', 'тридцать')!r}  (Python не проверяет!)")

    # -------------------------------------------------------------
    # БАЗОВЫЕ ТИПЫ (Python 3.9+)
    # -------------------------------------------------------------
    # list[int], dict[str, int], set[str], tuple[int, str], ...
    # Вместо typing.List, typing.Dict — встроенные generic-типы.
    def process_numbers(nums: list[int]) -> int:
        return sum(nums)

    def word_count(text: str) -> dict[str, int]:
        counts: dict[str, int] = {}
        for word in text.split():
            counts[word] = counts.get(word, 0) + 1
        return counts

    print(f"\n  process_numbers([1,2,3]) = {process_numbers([1, 2, 3])}")
    print(f"  word_count('a b a')      = {word_count('a b a')}")

    # -------------------------------------------------------------
    # Optional / Union (3.10+ — оператор |)
    # -------------------------------------------------------------
    # Optional[X] — X или None. Эквивалент Union[X, None].
    # С 3.10: X | None.
    def find_user(user_id: int) -> Optional[str]:
        """Возвращает имя или None."""
        users = {1: "Иван", 2: "Мария"}
        return users.get(user_id)

    print(f"\n  find_user(1) = {find_user(1)!r}")
    print(f"  find_user(9) = {find_user(9)!r}")

    # Union[X, Y] — одно из двух. С 3.10: X | Y.
    def to_number(value: Union[int, str]) -> int:
        return int(value) if isinstance(value, str) else value

    # То же самое с синтаксисом 3.10+:
    def to_number_310(value: int | str) -> int:
        return int(value) if isinstance(value, str) else value

    print(f"  to_number('42') = {to_number('42')}")

    # -------------------------------------------------------------
    # Any — «любой тип» (отключает проверку)
    # -------------------------------------------------------------
    # Используйте, только если действительно не знаете тип
    # (например, результат json.loads()).
    def process_any(data: Any) -> Any:
        return data

    print(f"\n  process_any(42) = {process_any(42)}")

    # -------------------------------------------------------------
    # Callable — функция
    # -------------------------------------------------------------
    # Callable[[arg_types...], return_type].
    def apply(func: Callable[[int], int], x: int) -> int:
        return func(x)

    print(f"\n  apply(lambda x: x*2, 5) = {apply(lambda x: x * 2, 5)}")

    # Callable[..., int] — любая сигнатура, возвращает int.
    def call_anything(func: Callable[..., int], *args) -> int:
        return func(*args)

    # -------------------------------------------------------------
    # Sequence, Mapping, Iterable — абстракции
    # -------------------------------------------------------------
    # Sequence[T] — list/tuple/str (всё, что поддерживает
    #   индексацию и len).
    # Mapping[K, V] — dict (ключи-значения).
    # Iterable[T] — что угодно для for.
    # Использование АБСТРАКЦИЙ вместо конкретных типов —
    # гибче (принимайте list/tuple/что угодно).
    def total_score(scores: Sequence[int]) -> int:
        """Принимает любой Sequence — list, tuple, ..."""
        return sum(scores)

    print(f"\n  total_score([1,2,3]) = {total_score([1, 2, 3])}")
    print(f"  total_score((1,2,3)) = {total_score((1, 2, 3))}")

    # Mapping — принимает dict и MappingProxyType (неизменяемый dict).
    def get_setting(config: Mapping[str, str], key: str) -> str:
        return config.get(key, "")

    print(f"  get_setting(...) = {get_setting({'a': '1'}, 'a')!r}")

    # -------------------------------------------------------------
    # TypeVar — обобщённые типы (generics)
    # -------------------------------------------------------------
    # T = TypeVar('T') — «некоторый тип».
    # Функция работает с любым T, сохраняя тип между входом и выходом.
    T = TypeVar("T")

    def first(items: list[T]) -> T:
        """Возвращает первый элемент — того же типа, что список."""
        return items[0]

    # mypy поймёт: first([1,2,3]) → int, first(["a"]) → str.
    print(f"\n  first([1,2,3]) = {first([1, 2, 3])!r}")
    print(f"  first(['a','b']) = {first(['a', 'b'])!r}")

    # Ограниченный TypeVar:
    # T = TypeVar('T', int, float) — только int или float.
    Number = TypeVar("Number", int, float)

    def double(x: Number) -> Number:
        return x * 2

    print(f"  double(3) = {double(3)}")
    print(f"  double(3.5) = {double(3.5)}")

    # -------------------------------------------------------------
    # Generic — обобщённые классы
    # -------------------------------------------------------------
    # class Box(Generic[T]): ... — класс с типом-параметром.
    class Box(Generic[T]):
        def __init__(self, value: T) -> None:
            self.value = value

        def get(self) -> T:
            return self.value

    box_int = Box(42)
    box_str = Box("hello")
    print(f"\n  Box[int].get() = {box_int.get()!r}")
    print(f"  Box[str].get() = {box_str.get()!r}")

    # -------------------------------------------------------------
    # Literal — конкретные значения
    # -------------------------------------------------------------
    # Literal["red", "green", "blue"] — только эти строки.
    # Полезно для параметров-«режимов».
    def set_color(color: Literal["red", "green", "blue"]) -> None:
        print(f"    цвет: {color}")

    print("\n  Literal:")
    set_color("red")   # OK
    # set_color("yellow")  # mypy: ошибка

    # -------------------------------------------------------------
    # TypedDict — типизированный dict
    # -------------------------------------------------------------
    # Обычный dict[str, int] не различает ключи.
    # TypedDict задаёт конкретные ключи и их типы.
    class User(TypedDict):
        id: int
        name: str
        email: Optional[str]

    user: User = {"id": 1, "name": "Иван", "email": None}
    print(f"\n  TypedDict: {user}")
    # mypy проверит: {'id': 'строка', ...} — ошибка.

    # -------------------------------------------------------------
    # Protocol — структурная типизация (duck typing)
    # -------------------------------------------------------------
    # Опишите «набор методов», не требуя наследования.
    @runtime_checkable
    class Drawable(Protocol):
        def draw(self) -> str:
            ...

    class Circle:
        def draw(self) -> str:
            return "рисуем круг"

    class Square:
        def draw(self) -> str:
            return "рисуем квадрат"

    class NotDrawable:
        pass

    c = Circle()
    print(f"\n  Protocol: isinstance(Circle(), Drawable) = {isinstance(c, Drawable)}")
    print(f"  Protocol: isinstance(NotDrawable(), Drawable) = {isinstance(NotDrawable(), Drawable)}")

    # -------------------------------------------------------------
    # NewType — «новый тип» на основе существующего
    # -------------------------------------------------------------
    # UserId = NewType('UserId', int) — как int, но с отдельным типом.
    # Защищает от «передачи не того int».
    UserId = NewType("UserId", int)
    OrderId = NewType("OrderId", int)

    user_id = UserId(42)
    # order_id = OrderId(user_id)  # mypy: ошибка — разные типы!

    print(f"\n  NewType: UserId(42) = {user_id!r}")

    # -------------------------------------------------------------
    # TypeAlias — псевдонимы типов
    # -------------------------------------------------------------
    # Matrix = list[list[float]] — читаемее, чем полное выражение.
    Matrix: TypeAlias = list[list[float]]

    def transpose(m: Matrix) -> Matrix:
        return [[m[j][i] for j in range(len(m))] for i in range(len(m[0]))]

    matrix = [[1.0, 2.0], [3.0, 4.0]]
    print(f"\n  Matrix транспонирование: {transpose(matrix)}")

    # -------------------------------------------------------------
    # Final — константа
    # -------------------------------------------------------------
    # Final[тип] — «не переопределять».
    MAX_SIZE: Final[int] = 1024
    print(f"\n  Final: MAX_SIZE = {MAX_SIZE}")

    # -------------------------------------------------------------
    # NoReturn / Never — функция не возвращает
    # -------------------------------------------------------------
    # NoReturn (устаревшее) / Never (3.11+) — функция никогда
    # не завершается нормально (бросает, sys.exit).
    def fail(message: str) -> NoReturn:
        raise RuntimeError(message)

    print("\n  NoReturn: функция, которая всегда бросает.")
    try:
        fail("тестовая ошибка")
    except RuntimeError as exc:
        print(f"    поймано: {exc}")

    # -------------------------------------------------------------
    # overload — перегрузка по типам
    # -------------------------------------------------------------
    # В Python нет настоящей перегрузки, но можно описать
    # «разные типы возврата в зависимости от аргументов».
    @overload
    def parse(value: str) -> int: ...
    @overload
    def parse(value: bytes) -> str: ...
    def parse(value):
        if isinstance(value, str):
            return int(value)
        if isinstance(value, bytes):
            return value.decode()
        raise TypeError

    print(f"\n  overload: parse('42') = {parse('42')!r}")
    print(f"  overload: parse(b'hi') = {parse(b'hi')!r}")

    # -------------------------------------------------------------
    # Annotated — дополнительные метаданные
    # -------------------------------------------------------------
    # Annotated[int, "описание"] — тип + метаданные.
    # Полезно для валидации (pydantic, FastAPI).
    def create_item(
        name: Annotated[str, "имя пользователя"],
        age: Annotated[int, "возраст от 0 до 150"],
    ) -> dict:
        return {"name": name, "age": age}

    print(f"\n  Annotated: {create_item('Иван', 30)}")

    # -------------------------------------------------------------
    # cast — явное приведение типа (для mypy)
    # -------------------------------------------------------------
    # В рантайме ничего не делает. Говорит mypy:
    # «поверь, что это нужный тип».
    # Используйте, если знаете больше mypy (например, после
    # проверки isinstance в другом месте).
    def get_value(data: dict) -> int:
        value = data.get("count")
        # mypy думает: Any | None. Мы знаем: int (после валидации).
        return cast(int, value) if value is not None else 0

    print(f"\n  cast: {get_value({'count': 5})}")

    # -------------------------------------------------------------
    # get_type_hints — получить аннотации в рантайме
    # -------------------------------------------------------------
    # Возвращает разрешённые аннотации (строки раскрываются).
    hints = get_type_hints(greet)
    print(f"\n  get_type_hints(greet) = {hints}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ПОЛНАЯ ФУНКЦИЯ С АННОТАЦИЯМИ
    # -------------------------------------------------------------
    def fetch_users(
        min_age: int = 0,
        max_age: Optional[int] = None,
        *tags: str,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Получить пользователей с фильтрами."""
        # Имитация.
        return [
            {"id": 1, "name": "Иван", "age": 30},
            {"id": 2, "name": "Мария", "age": 25},
        ]

    users = fetch_users(min_age=18, limit=10)
    print(f"\n  fetch_users: {len(users)} пользователей")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. Аннотации НЕ проверяются в рантайме — это задача mypy/pyright.
    2. С 3.9+ пишите list[int] вместо List[int] (встроенные generic).
    3. С 3.10+ пишите int | None вместо Optional[int].
    4. Sequence/Mapping/Iterable — абстракции (гибче, чем list/dict).
    5. TypeVar — для обобщённых функций и классов (Generic).
    6. Protocol — структурная типизация (duck typing).
    7. TypedDict — типизированные dict с конкретными ключами.
    8. Literal — «только эти значения» (mode='read'/'write').
    9. Annotated — тип + метаданные (валидация, pydantic).
   10. cast — «поверь mypy» (в рантайме ничего не делает).
   11. Не аннотируйте всё подряд — аннотируйте ПУБЛИЧНЫЕ API.
""")


# =====================================================================
# РАЗДЕЛ 4. CONTEXTLIB — КОНТЕКСТНЫЕ МЕНЕДЖЕРЫ
# =====================================================================

def demo_contextlib() -> None:
    """
    contextlib — утилиты для контекстных менеджеров (with).

    ЗАЧЕМ:
      - Писать свои контекстные менеджеры без классов
        (через @contextmanager).
      - Подавлять исключения (suppress).
      - Перенаправлять stdout/stderr (redirect_stdout/stderr).
      - Комбинировать несколько контекстов (ExitStack).
      - Временно менять директорию (chdir).
      - «Пустой» контекст (nullcontext).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Управление ресурсами в своих функциях.
      - Тесты (перехват вывода, подавление ошибок).
      - Утилиты (временные файлы, смена настроек).
      - Комбинация множества контекстов (ExitStack).
    """
    print("\n" + "=" * 60)
    print("4. CONTEXTLIB")
    print("=" * 60)

    # -------------------------------------------------------------
    # @contextmanager — свой контекстный менеджер
    # -------------------------------------------------------------
    # Превращает генератор в контекстный менеджер.
    # Всё до yield — «__enter__».
    # Всё после yield (в finally) — «__exit__».
    # Если в блоке with было исключение — оно «упадёт» в yield.
    # Возврат True в обработке — подавить исключение.

    @contextmanager
    def timer(label: str):
        """Замеряет время выполнения блока with."""
        import time
        start = time.perf_counter()
        print(f"    [{label}] старт")
        try:
            yield    # ← в этой точке выполняется тело with
        finally:
            elapsed = time.perf_counter() - start
            print(f"    [{label}] прошло {elapsed:.6f} сек")

    print("\n  @contextmanager — timer:")
    with timer("сумма"):
        total = sum(range(100_000))
    print(f"    total = {total}")

    # -------------------------------------------------------------
    # yield возвращает значение → попадает в `as x`
    # -------------------------------------------------------------
    @contextmanager
    def managed_resource(name: str):
        """Открывает «ресурс», возвращает его из __enter__."""
        print(f"    [open] {name}")
        resource = {"name": name, "open": True}
        try:
            yield resource    # ← значение попадёт в `as r`
        finally:
            resource["open"] = False
            print(f"    [close] {name}")

    print("\n  @contextmanager с возвратом:")
    with managed_resource("db") as r:
        print(f"    работаю с {r}")
    print(f"    после with: {r}")

    # -------------------------------------------------------------
    # suppress — подавить исключения
    # -------------------------------------------------------------
    # suppress(*exceptions) — контекст, в котором указанные
    # исключения игнорируются (не пробрасываются).
    print("\n  suppress:")
    with suppress(FileNotFoundError):
        # Если файла нет — исключение подавляется.
        os.remove("/nonexistent/path/file.txt")
    print("    после suppress — код продолжается")

    # ВАЖНО: НЕ используйте suppress(Exception) — это глотает ВСЁ.
    # Ловите конкретные исключения.

    # -------------------------------------------------------------
    # redirect_stdout / redirect_stderr — перенаправить вывод
    # -------------------------------------------------------------
    # Полезно для тестов: перехватить print().
    # Или для «тихого» вызова функции.
    print("\n  redirect_stdout:")

    def noisy_function() -> str:
        """Печатает что-то в stdout."""
        print("    это сообщение перехвачено!")
        return "результат"

    buffer = io.StringIO()
    with redirect_stdout(buffer):
        result = noisy_function()
    print(f"    result = {result!r}")
    print(f"    перехвачено: {buffer.getvalue()!r}")

    # То же для stderr:
    err_buffer = io.StringIO()
    with redirect_stderr(err_buffer):
        print("    это в stderr", file=sys.stderr)
    print(f"    stderr перехвачен: {err_buffer.getvalue()!r}")

    # -------------------------------------------------------------
    # nullcontext — «пустой» контекст
    # -------------------------------------------------------------
    # nullcontext(value) — ничего не делает при входе/выходе,
    # возвращает value из __enter__.
    # Зачем: условное использование контекста.
    #
    # Пример: если пользователь передал файл — открываем,
    # если None — «пустой контекст».
    def process(source=None):
        # Если source — путь, открываем файл; если None — «пустышка».
        cm = open(source, "r") if source else nullcontext(io.StringIO("default content"))
        with cm as f:
            return f.read()

    print(f"\n  nullcontext:")
    print(f"    process() = {process()!r}")

    # -------------------------------------------------------------
    # closing — автоматически вызывать .close()
    # -------------------------------------------------------------
    # closing(obj) — при выходе из with вызовет obj.close().
    # Полезно для объектов с .close() (не файлов — они уже
    # поддерживают with).
    class CustomResource:
        def __init__(self) -> None:
            self.closed = False

        def close(self) -> None:
            self.closed = True
            print("    [CustomResource.close()]")

    print("\n  closing:")
    with closing(CustomResource()) as r:
        print("    работаю с ресурсом")
    print(f"    closed = {r.closed}")

    # -------------------------------------------------------------
    # ExitStack — комбинация нескольких контекстов
    # -------------------------------------------------------------
    # ExitStack — «стек» контекстных менеджеров.
    # Позволяет входить в несколько with ДИНАМИЧЕСКИ
    # (не зная заранее, сколько их).
    # При выходе из with все они будут закрыты в обратном порядке.
    print("\n  ExitStack:")

    # Пример: открыть несколько файлов (заранее неизвестно сколько).
    with tempfile.TemporaryDirectory() as tmp:
        paths = [Path(tmp) / f"file{i}.txt" for i in range(3)]
        for p in paths:
            p.write_text(f"content of {p.name}", encoding="utf-8")

        with ExitStack() as stack:
            # enter_context(cm) — войти в контекст.
            # Файл откроется и будет закрыт при выходе из with.
            files = [stack.enter_context(open(p, "r", encoding="utf-8")) for p in paths]

            # Читаем все файлы.
            for f in files:
                print(f"    {f.name}: {f.read()!r}")

        # Все файлы закрыты!
        print("    все файлы закрыты")

    # -------------------------------------------------------------
    # chdir — временно сменить директорию
    # -------------------------------------------------------------
    # chdir(path) — контекст, в котором cwd = path.
    # При выходе — возврат к исходной директории.
    # Удобно для «сделать что-то в другой папке».
    print("\n  chdir:")
    original_cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        with chdir(tmp):
            print(f"    cwd внутри with: {os.getcwd() == tmp}")
        print(f"    cwd после with:  {os.getcwd() == original_cwd}")

    # -------------------------------------------------------------
    # @asynccontextmanager — для async
    # -------------------------------------------------------------
    # Аналог @contextmanager для `async with`.
    # Используется в асинхронном коде (asyncio, aiohttp).
    print("\n  @asynccontextmanager — для async with (см. asyncio).")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. @contextmanager — генератор с yield; всё до yield — __enter__,
       всё после (в finally) — __exit__.
    2. Возврат True из __exit__ подавляет исключение.
    3. suppress(конкретное_исключение) — НЕ suppress(Exception)!
    4. redirect_stdout/stderr — для тестов и «тихих» вызовов.
    5. nullcontext — «пустышка» для условного with.
    6. closing(obj) — автоматический .close() при выходе.
    7. ExitStack — динамическая комбинация контекстов.
    8. chdir — временная смена cwd.
    9. @asynccontextmanager — для async with.
""")


# =====================================================================
# РАЗДЕЛ 5. UUID — УНИКАЛЬНЫЕ ИДЕНТИФИКАТОРЫ
# =====================================================================

def demo_uuid() -> None:
    """
    uuid — уникальные идентификаторы (UUID).

    UUID — 128-битное число, обычно в виде 36 символов:
        550e8400-e29b-41d4-a716-446655440000

    ВЕРСИИ:
      UUID1 — время + MAC-адрес. Уникален, но выдаёт MAC
              (проблема приватности!).
      UUID3 — MD5(namespace, name). Детерминированный.
      UUID4 — случайный. «Самый UUID4», безопасный, не выдаёт
              ничего о системе. Рекомендуется для большинства задач.
      UUID5 — SHA1(namespace, name). Детерминированный (надёжнее UUID3).

    ЗАЧЕМ:
      - Уникальные ID для записей в БД (вместо auto-increment).
      - Идентификаторы сессий, токенов.
      - Имена файлов (избежать коллизий).
      - Распределённые системы (не требуют координации).
      - Content-addressed storage (UUID5 — хеш содержимого).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Везде, где нужен уникальный ID.
      - UUID4 — по умолчанию (случайный, безопасный).

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Для паролей/токенов — secrets (криптостойкость).
      - Для коротких ID — есть nanoid/shortuuid.
    """
    print("\n" + "=" * 60)
    print("5. UUID")
    print("=" * 60)

    # -------------------------------------------------------------
    # UUID4 — СЛУЧАЙНЫЙ (рекомендуемый)
    # -------------------------------------------------------------
    # uuid.uuid4() — случайный UUID. 122 случайных бита
    # (остальные — версия и variant).
    # Практически невозможно предсказать/сгенерировать тот же.
    u4 = uuid.uuid4()
    print(f"  uuid4(): {u4}")
    print(f"  str:     {str(u4)}")
    print(f"  bytes:   {u4.bytes!r}")
    print(f"  version: {u4.version}")
    print(f"  hex:     {u4.hex}")

    # Уникальность:
    u4_2 = uuid.uuid4()
    print(f"  два разных: {u4 != u4_2}")

    # -------------------------------------------------------------
    # UUID1 — ВРЕМЯ + MAC
    # -------------------------------------------------------------
    # uuid.uuid1() — уникален (время + MAC-адрес).
    # ⚠️ ВЫДАЁТ MAC-АДРЕС (проблема приватности).
    # С node= можно задать свой «узел» (для анонимности).
    u1 = uuid.uuid1()
    print(f"\n  uuid1(): {u1}")

    # -------------------------------------------------------------
    # UUID3 и UUID5 — ДЕТЕРМИНИРОВАННЫЕ
    # -------------------------------------------------------------
    # uuid.uuid3(namespace, name) — MD5(namespace + name).
    # uuid.uuid5(namespace, name) — SHA1(namespace + name).
    #
    # «Namespace» — UUID-пространство имён.
    # Стандартные: uuid.NAMESPACE_DNS, NAMESPACE_URL, NAMESPACE_OID, NAMESPACE_X500.
    # Или свой: uuid.uuid4() (используется как «семя»).
    #
    # ДЕТЕРМИНИРОВАН: одинаковый (namespace, name) → одинаковый UUID.
    # Полезно для content-addressed storage.

    # DNS-имя → UUID.
    u5 = uuid.uuid5(uuid.NAMESPACE_DNS, "example.com")
    print(f"\n  uuid5(DNS, 'example.com'): {u5}")
    # Тот же input — тот же UUID.
    u5_again = uuid.uuid5(uuid.NAMESPACE_DNS, "example.com")
    print(f"  детерминирован: {u5 == u5_again}")

    # Другое имя — другой UUID.
    u5_other = uuid.uuid5(uuid.NAMESPACE_DNS, "other.com")
    print(f"  другое имя: {u5 != u5_other}")

    # UUID3 (MD5).
    u3 = uuid.uuid3(uuid.NAMESPACE_DNS, "example.com")
    print(f"  uuid3(DNS, 'example.com'): {u3}")

    # -------------------------------------------------------------
    # UUID ИЗ СТРОКИ / БАЙТОВ
    # -------------------------------------------------------------
    # uuid.UUID(hex_str) — создать из hex-строки (или UUID-строки).
    # ValueError, если строка некорректна.
    parsed = uuid.UUID("550e8400-e29b-41d4-a716-446655440000")
    print(f"\n  UUID из строки: {parsed}")
    print(f"  version: {parsed.version}")

    # Из bytes:
    u4_bytes = u4.bytes
    restored = uuid.UUID(bytes=u4_bytes)
    print(f"  UUID из bytes: {restored == u4}")

    # Из int:
    u4_int = u4.int
    restored2 = uuid.UUID(int=u4_int)
    print(f"  UUID из int:   {restored2 == u4}")

    # -------------------------------------------------------------
    # ОБРАТНО В СТРОКУ / БАЙТЫ
    # -------------------------------------------------------------
    # str(uuid) — с дефисами.
    # uuid.hex — без дефисов (32 символа).
    # uuid.bytes — 16 байт.
    # uuid.urn — urn:uuid:...
    print(f"\n  str:   {str(u4)}")
    print(f"  hex:   {u4.hex}")
    print(f"  urn:   {u4.urn}")

    # -------------------------------------------------------------
    # ВАЛИДАЦИЯ
    # -------------------------------------------------------------
    def is_valid_uuid(s: str) -> bool:
        try:
            uuid.UUID(s)
            return True
        except ValueError:
            return False

    print(f"\n  is_valid_uuid('550e8400-...') = {is_valid_uuid('550e8400-e29b-41d4-a716-446655440000')}")
    print(f"  is_valid_uuid('not-a-uuid') = {is_valid_uuid('not-a-uuid')}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР
    # -------------------------------------------------------------
    # Генерация уникальных имён файлов.
    def unique_filename(prefix: str = "file", extension: str = "txt") -> str:
        return f"{prefix}_{uuid.uuid4().hex}.{extension}"

    print(f"\n  пример: {unique_filename()}")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. UUID4 — случайный, рекомендуемый для большинства задач.
    2. UUID1 — время+MAC, ⚠️ выдаёт MAC-адрес (приватность!).
    3. UUID5 (SHA1) и UUID3 (MD5) — детерминированные (namespace+name).
    4. UUID строкой = 36 символов (с дефисами). Hex = 32.
    5. Для паролей/токенов — secrets, не uuid!
    6. UUID как ID в БД: не «упакован» (в отличие от int64),
       зато глобально уникален. Для больших БД — может быть
       проблема индексов. Используйте UUIDv7 (сторонний) или
       ULID для «временных» UUID.
""")


# =====================================================================
# РАЗДЕЛ 6. DIFLIB — СРАВНЕНИЕ ТЕКСТОВ
# =====================================================================

def demo_difflib() -> None:
    """
    difflib — сравнение последовательностей (текстов).

    ЗАЧЕМ:
      - Diff двух текстов (unified, context, ndiff).
      - Нечёткий поиск (get_close_matches) — «похожие слова».
      - Коэффициент сходства (SequenceMatcher.ratio).
      - Патчи (unified_diff) — для версионирования.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Показать разницу между версиями файлов.
      - «Подсказал ли я правильное имя?» (fuzzy search).
      - Проверка «насколько похожи тексты».

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Сравнение больших бинарных файлов (там другой подход).
      - Сравнение кода — есть ast-инструменты.
    """
    print("\n" + "=" * 60)
    print("6. DIFLIB")
    print("=" * 60)

    # -------------------------------------------------------------
    # UNIFIED DIFF
    # -------------------------------------------------------------
    # difflib.unified_diff(a, b, fromfile=, tofile=, lineterm=) —
    # итератор строк в формате unified diff.
    # Как в `git diff`.
    text_a = [
        "line 1\n",
        "line 2\n",
        "line 3\n",
        "line 4\n",
    ]
    text_b = [
        "line 1\n",
        "line 2 modified\n",
        "line 3\n",
        "line 5 new\n",
    ]

    diff_lines = list(difflib.unified_diff(
        text_a, text_b,
        fromfile="a.txt", tofile="b.txt",
        lineterm="",
    ))
    print("  unified diff:")
    for line in diff_lines:
        print(f"    {line}")

    # -------------------------------------------------------------
    # NDIF — БОЛЕЕ ПОНЯТНЫЙ
    # -------------------------------------------------------------
    # ndiff(a, b) — с пометками -/+ и «?» для изменённых частей.
    # Хорошо для «человеческого» показа.
    print("\n  ndiff:")
    for line in difflib.ndiff(text_a, text_b):
        print(f"    {line.rstrip()}")

    # -------------------------------------------------------------
    # UNIFIED DIFF: ТОЛЬКО ИЗМЕНЕНИЯ
    # -------------------------------------------------------------
    # context_diff — с контекстом (тоже формат patch).
    # unified_diff — стандартный (git-стиль).
    # Если нужны только строки-изменения — фильтруйте.

    # -------------------------------------------------------------
    # SEQUENCE MATCHER — КОЭФФИЦИЕНТ СХОДСТВА
    # -------------------------------------------------------------
    # SequenceMatcher(a, b).ratio() — от 0.0 до 1.0.
    # 1.0 = идентичны, 0.0 = ничего общего.
    print("\n  SequenceMatcher.ratio():")
    pairs = [
        ("hello", "hello"),
        ("hello", "hallo"),
        ("hello", "world"),
        ("python", "pythonista"),
    ]
    for a, b in pairs:
        ratio = difflib.SequenceMatcher(None, a, b).ratio()
        print(f"    {a!r:12} vs {b!r:14} → {ratio:.3f}")

    # -------------------------------------------------------------
    # GET_CLOSE_MATCHES — НЕЧЁТКИЙ ПОИСК
    # -------------------------------------------------------------
    # difflib.get_close_matches(word, possibilities, n=3, cutoff=0.6) —
    # найти n самых похожих строк.
    # Классика: подсказка при опечатке.
    print("\n  get_close_matches:")
    words = ["python", "javascript", "java", "ruby", "perl", "go"]
    for query in ["pyton", "javas", "ruby"]:
        matches = difflib.get_close_matches(query, words, n=3, cutoff=0.6)
        print(f"    '{query}' → {matches}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: «ВЫ ИМЕЛИ В ВИДУ?»
    # -------------------------------------------------------------
    # Классический паттерн для CLI/API: если пользователь ввёл
    # неизвестную команду — подсказать похожую.
    available_commands = ["install", "uninstall", "update", "upgrade", "search"]
    user_input = "instal"   # опечатка

    matches = difflib.get_close_matches(user_input, available_commands, n=1)
    if matches:
        print(f"\n  «{user_input}» — вы имели в виду «{matches[0]}»?")

    # -------------------------------------------------------------
    # ПАТЧ ИЗ DIFF
    # -------------------------------------------------------------
    # unified_diff можно сохранить в файл как .patch —
    # потом применить через `patch` (системная утилита) или
    # самому (не в stdlib — pip install unidiff).
    print("\n  unified_diff → .patch → `patch` (системная утилита).")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. unified_diff — как `git diff` (стандартный формат).
    2. ndiff — с пометками -/+ и «?» (удобнее для «человеческого» показа).
    3. SequenceMatcher.ratio() — коэффициент сходства 0..1.
    4. get_close_matches — нечёткий поиск («вы имели в виду?»).
    5. Для больших файлов — читайте построчно (не грузите всё).
    6. difflib НЕ знает о структуре (Python, JSON, ...) — только текст.
""")


# =====================================================================
# РАЗДЕЛ 7. TEXTWRAP — ФОРМАТИРОВАНИЕ ТЕКСТА
# =====================================================================

def demo_textwrap() -> None:
    """
    textwrap — форматирование текста: обёртка, отступы, выравнивание.

    ЗАЧЕМ:
      - Обернуть длинные строки по ширине (терминал, документ).
      - Добавить/убрать отступы (dedent).
      - Сократить строку с многоточием (shorten).
      - Выровнять текст (для отчётов, таблиц).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Печать длинных сообщений (CLI, отчёты).
      - Генерация документации/README.
      - Форматирование help-сообщений.
    """
    print("\n" + "=" * 60)
    print("7. TEXTWRAP")
    print("=" * 60)

    # -------------------------------------------------------------
    # fill — обернуть и вернуть строку
    # -------------------------------------------------------------
    # textwrap.fill(text, width=80, **kwargs) — вернуть строку
    # с переносами (по словам).
    long_text = (
        "Python — это высокоуровневый язык программирования общего назначения "
        "с динамической типизацией. Он широко используется для веб-разработки, "
        "анализа данных, машинного обучения и автоматизации."
    )

    wrapped = textwrap.fill(long_text, width=40)
    print("  fill(width=40):")
    for line in wrapped.splitlines():
        print(f"    |{line}|")

    # -------------------------------------------------------------
    # wrap — то же, но список строк
    # -------------------------------------------------------------
    lines = textwrap.wrap(long_text, width=40)
    print(f"\n  wrap(width=40) → {len(lines)} строк")
    print(f"  первая: {lines[0]!r}")

    # -------------------------------------------------------------
    # dedent — убрать общий отступ
    # -------------------------------------------------------------
    # Классический приём: тройные кавычки с отступом → чистый текст.
    indented = """
        Это
        многострочный
        текст
        с отступом
    """
    print(f"\n  dedent:")
    print(f"    было (repr): {indented[:40]!r}...")
    cleaned = textwrap.dedent(indented)
    print(f"    стало (repr): {cleaned[:40]!r}...")

    # -------------------------------------------------------------
    # indent — добавить отступ
    # -------------------------------------------------------------
    # indent(text, prefix) — добавить prefix к каждой строке.
    # Удобно для вложенных блоков (например, в логах).
    prefixed = textwrap.indent("строка 1\nстрока 2\nстрока 3", prefix="  ")
    print(f"\n  indent с '  ': {prefixed!r}")

    # predicate= — какие строки отступать (например, только непустые).
    prefixed2 = textwrap.indent(
        "строка 1\n\nстрока 3",
        prefix="  ",
        predicate=lambda line: bool(line.strip()),   # не пустые
    )
    print(f"  indent (не пустые): {prefixed2!r}")

    # -------------------------------------------------------------
    # shorten — сократить строку
    # -------------------------------------------------------------
    # shorten(text, width, placeholder=' [...]') — обрезать до width,
    # добавив placeholder.
    # Классика: «предпросмотр» в списках.
    text = "Это очень длинный текст, который не помещается в колонку"
    short = textwrap.shorten(text, width=30, placeholder="...")
    print(f"\n  shorten(width=30): {short!r}")

    # -------------------------------------------------------------
    # TextWrapper — переиспользуемый объект
    # -------------------------------------------------------------
    # Если параметры одинаковые — создайте один TextWrapper.
    wrapper = textwrap.TextWrapper(
        width=40,
        initial_indent="  ",     # отступ для первой строки.
        subsequent_indent="    ", # отступ для последующих.
    )
    print("\n  TextWrapper (с отступами):")
    for line in wrapper.wrap(long_text):
        print(f"    |{line}|")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: HELP-СООБЩЕНИЕ
    # -------------------------------------------------------------
    help_text = textwrap.dedent("""
        Использование: mytool [OPTIONS] FILE...

        Описание:
            Утилита для обработки файлов. Принимает один или несколько
            файлов и выполняет указанную операцию.

        Опции:
            -h, --help      показать эту справку
            -v, --verbose   подробный вывод
            -o, --output    путь для результата
    """).strip()
    print("\n  help-сообщение:")
    print(textwrap.indent(help_text, "    "))

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. fill — строка; wrap — список строк.
    2. dedent — убрать общий отступ (тройные кавычки!).
    3. indent — добавить отступ (для вложенности).
    4. shorten — обрезать с placeholder.
    5. TextWrapper — переиспользуемый объект (если настроек много).
    6. textwrap ломает строки по словам (если можно),
       а не посимвольно (по умолчанию).
""")


# =====================================================================
# РАЗДЕЛ 8. SHLEX — РАЗБОР SHELL-КОМАНД
# =====================================================================

def demo_shlex() -> None:
    """
    shlex — лексический разбор shell-команд (как в bash).

    ЗАЧЕМ:
      - Разобрать строку команды в список аргументов (как shell).
      - Собрать команду из списка с корректным экранированием.
      - Читать shell-подобные конфиги.
      - Безопасный парсинг «пользовательских команд».

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Пользователь вводит команду, вы её разбираете.
      - Собираете subprocess-вызов из «человеческой» строки.
      - Парсите shell-конфиги (например, .bashrc-фрагменты).

    ⚠️ БЕЗОПАСНОСТЬ:
      - shlex.split() безопасен (только разбор, без выполнения!).
      - НО subprocess с shell=True + пользовательский ввод = RCE!
      - Всегда передавайте subprocess список (не строку) и
        БЕЗ shell=True, если можно.
    """
    print("\n" + "=" * 60)
    print("8. SHLEX")
    print("=" * 60)

    # -------------------------------------------------------------
    # SPLIT — РАЗОБРАТЬ КОМАНДУ
    # -------------------------------------------------------------
    # shlex.split(cmd) — разбить на аргументы как shell.
    # Учитывает кавычки ('...', "..."), экранирование (\).
    # Это безопасно (не выполняет команду!).
    cmd = 'ls -la "my folder" --color=auto'
    parts = shlex.split(cmd)
    print(f"  split({cmd!r}):")
    print(f"    {parts}")

    # Кавычки обрабатываются правильно:
    # 'my folder' → один аргумент (не два).
    # Экранирование:
    cmd2 = r'echo "hello world" it\'s'
    print(f"\n  split({cmd2!r}):")
    print(f"    {shlex.split(cmd2)}")

    # -------------------------------------------------------------
    # QUOTE — ЭКРАНИРОВАТЬ СТРОКУ
    # -------------------------------------------------------------
    # shlex.quote(s) — обернуть в кавычки/экранировать так,
    # чтобы shell разобрал как ОДИН аргумент.
    # Классическое применение: собрать команду для subprocess.
    dangerous = "hello world; rm -rf /"
    quoted = shlex.quote(dangerous)
    print(f"\n  quote({dangerous!r}):")
    print(f"    {quoted!r}")
    # Теперь это безопасно: shell воспримет как один аргумент.

    # -------------------------------------------------------------
    # JOIN — СОБРАТЬ КОМАНДУ
    # -------------------------------------------------------------
    # shlex.join(args) — собрать из списка в строку
    # (с quote каждого аргумента).
    args = ["echo", "hello world", "with $pecial chars"]
    joined = shlex.join(args)
    print(f"\n  join({args}):")
    print(f"    {joined!r}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: БЕЗОПАСНЫЙ SUBPROCESS
    # -------------------------------------------------------------
    # Пользователь ввёл команду. Мы хотим выполнить «безопасно».
    # ПЛОХО:
    #   user_input = input("cmd> ")
    #   subprocess.run(user_input, shell=True)  # ⚠️ RCE!
    #
    # ХОРОШО:
    #   parts = shlex.split(user_input)  # разобрать в список
    #   subprocess.run(parts)            # БЕЗ shell=True
    #   → shell не интерпретирует ; | && $(...) и т.д.
    user_input = 'echo "hello; world" && ls'
    parts = shlex.split(user_input)
    print(f"\n  безопасный разбор: {parts}")
    print("  (subprocess.run(parts) без shell=True — безопасно)")

    # -------------------------------------------------------------
    # SHLEX-ОБЪЕКТ: ПОТОКОВЫЙ РАЗБОР
    # -------------------------------------------------------------
    # shlex.shlex(source) — объект-лексер.
    # .get_token() — следующий токен.
    # Полезно для больших потоков (не грузим всё в память).
    lexer = shlex.shlex("one two 'three four' five")
    # Указываем, что пробелы — разделители (по умолчанию).
    tokens = list(lexer)
    print(f"\n  shlex.shlex: {tokens}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ПАРСИНГ КОНФИГА
    # -------------------------------------------------------------
    # Формат shell-переменных:
    config_text = """
    NAME="Иван"
    AGE=30
    CITY='Санкт-Петербург'
    """
    print("\n  парсинг shell-конфига:")
    for line in config_text.strip().splitlines():
        line = line.strip()
        if not line or "=" not in line:
            continue
        key, _, value = line.partition("=")
        # shlex разберёт кавычки.
        value_parts = shlex.split(value)
        value = value_parts[0] if value_parts else ""
        print(f"    {key} = {value!r}")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. shlex.split — разобрать «как shell» (без выполнения).
    2. shlex.quote — безопасно экранировать аргумент.
    3. shlex.join — собрать из списка в shell-строку.
    4. subprocess с shell=True + пользовательский ввод = RCE!
       Используйте shlex.split → subprocess.run(parts).
    5. Для POSIX-shell — shlex.split(cmd, posix=True) (по умолчанию).
       Для Windows — posix=False.
""")


# =====================================================================
# РАЗДЕЛ 9. IPADDRESS — IP-АДРЕСА И СЕТИ
# =====================================================================

def demo_ipaddress() -> None:
    """
    ipaddress — работа с IPv4/IPv6 адресами и сетями.

    ЗАЧЕМ:
      - Валидация IP-адресов (проверка пользовательского ввода).
      - Проверка «принадлежит ли IP сети» (whitelist, geo).
      - Работа с CIDR (диапазоны, маски).
      - Генерация адресов в подсети.
      - Классификация (private/public/loopback).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Сетевые приложения (проверка адресов).
      - ACL/whitelist (диапазоны IP).
      - Логи/аналитика (геолокация, группировка).

    ВАЖНО:
      - ipaddress работает с IPv4 И IPv6.
      - Автоматически определяет версию (ip_address('::1') → IPv6).
      - Бросает ValueError на невалидных адресах.
    """
    print("\n" + "=" * 60)
    print("9. IPADDRESS")
    print("=" * 60)

    # -------------------------------------------------------------
    # IP-АДРЕС
    # -------------------------------------------------------------
    # ipaddress.ip_address(s) — создать адрес (IPv4 или IPv6).
    # Автоматически определяет версию.
    # ValueError, если невалидно.
    ip = ipaddress.ip_address("192.168.1.1")
    print(f"  ip_address('192.168.1.1') = {ip}")
    print(f"  версия: {ip.version}")

    ipv6 = ipaddress.ip_address("2001:db8::1")
    print(f"  ip_address('2001:db8::1') = {ipv6}")
    print(f"  версия: {ipv6.version}")

    # Классификация адресов:
    for addr in ["192.168.1.1", "8.8.8.8", "127.0.0.1", "10.0.0.1", "169.254.1.1"]:
        ip = ipaddress.ip_address(addr)
        print(f"\n  {addr}:")
        print(f"    is_private      = {ip.is_private}")
        print(f"    is_global       = {ip.is_global}")
        print(f"    is_loopback     = {ip.is_loopback}")
        print(f"    is_link_local   = {ip.is_link_local}")
        print(f"    is_multicast    = {ip.is_multicast}")
        print(f"    is_reserved     = {ip.is_reserved}")

    # -------------------------------------------------------------
    # СЕТЬ (CIDR)
    # -------------------------------------------------------------
    # ipaddress.ip_network('192.168.1.0/24') — сеть.
    # strict=True (по умолчанию) — адрес должен быть сетевым
    # (первым в диапазоне). Иначе — ValueError.
    # strict=False — «нормализует» (192.168.1.5/24 → 192.168.1.0/24).
    net = ipaddress.ip_network("192.168.1.0/24")
    print(f"\n  network: {net}")
    print(f"  network_address = {net.network_address}")
    print(f"  broadcast_address = {net.broadcast_address}")
    print(f"  netmask = {net.netmask}")
    print(f"  prefixlen = {net.prefixlen}")
    print(f"  num_addresses = {net.num_addresses}")

    # «Нормализация» — адрес может быть любым внутри сети.
    net2 = ipaddress.ip_network("192.168.1.5/24", strict=False)
    print(f"\n  strict=False: {net2}  (нормализовано)")

    # -------------------------------------------------------------
    # ПРИНАДЛЕЖНОСТЬ К СЕТИ
    # -------------------------------------------------------------
    # ip in network — True, если IP входит в сеть.
    print(f"\n  принадлежность:")
    ip1 = ipaddress.ip_address("192.168.1.5")
    ip2 = ipaddress.ip_address("192.168.2.5")
    print(f"    192.168.1.5 in 192.168.1.0/24? {ip1 in net}")
    print(f"    192.168.2.5 in 192.168.1.0/24? {ip2 in net}")

    # -------------------------------------------------------------
    # ИНТЕРФЕЙС (IP + маска)
    # -------------------------------------------------------------
    # ipaddress.ip_interface('192.168.1.5/24') — IP с маской.
    # Полезно для представления «адрес+маска» хоста.
    iface = ipaddress.ip_interface("192.168.1.5/24")
    print(f"\n  ip_interface: {iface}")
    print(f"  ip = {iface.ip}, network = {iface.network}")

    # -------------------------------------------------------------
    # ПЕРЕЧИСЛЕНИЕ АДРЕСОВ СЕТИ
    # -------------------------------------------------------------
    # net.hosts() — все «хостовые» адреса (без network и broadcast).
    # net — все адреса (включая network/broadcast).
    net_small = ipaddress.ip_network("192.168.1.0/29")   # 8 адресов
    print(f"\n  hosts в {net_small}:")
    for host in net_small.hosts():
        print(f"    {host}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ВАЛИДАЦИЯ И WHITELIST
    # -------------------------------------------------------------
    def is_valid_ip(s: str) -> bool:
        try:
            ipaddress.ip_address(s)
            return True
        except ValueError:
            return False

    def is_allowed(ip_str: str, allowed_ranges: list[str]) -> bool:
        """Проверить, входит ли IP в разрешённые диапазоны."""
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            return False
        for rng in allowed_ranges:
            if ip in ipaddress.ip_network(rng, strict=False):
                return True
        return False

    whitelist = ["10.0.0.0/8", "192.168.1.0/24", "127.0.0.1/32"]
    print(f"\n  whitelist: {whitelist}")
    for test_ip in ["10.1.2.3", "192.168.1.5", "192.168.2.5", "8.8.8.8"]:
        allowed = is_allowed(test_ip, whitelist)
        print(f"    {test_ip:15} → {'разрешён' if allowed else 'запрещён'}")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. ip_address — IPv4 и IPv6 автоматически (по формату).
    2. ip_network — CIDR-сеть; strict=False для «нормализации».
    3. ip_interface — адрес + маска (для хоста).
    4. «ip in network» — проверка принадлежности.
    5. hosts() — хостовые адреса (без network/broadcast).
    6. ValueError на невалидных адресах — используйте try/except.
    7. Для больших диапазонов «in network» — O(1) (не перебор!).
""")


# =====================================================================
# РАЗДЕЛ 10. UNICODEDATA — UNICODE-СВОЙСТВА
# =====================================================================

def demo_unicodedata() -> None:
    """
    unicodedata — Unicode-свойства символов.

    ЗАЧЕМ:
      - Нормализация строк (NFC/NFD/NFKC/NFKD).
      - Проверка категории символа (буква, цифра, пробел, ...).
      - Получить имя символа (для отладки/логов).
      - Убрать диакритику (é → e) — для «очистки» текста.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - «Нормализация» пользовательского ввода (NFC).
      - Сравнение строк, которые визуально одинаковы, но
        разные по кодам (é = e + combining accent).
      - «Очистка» текста (убрать акценты, эмодзи).
      - Инструменты обработки текста.

    ВАЖНО:
      - «é» может быть одной кодовой точкой (U+00E9) или
        двумя (e + U+0301). NFC/NFD приводят к одному виду!
      - Нормализация важна для сравнения и поиска.
    """
    print("\n" + "=" * 60)
    print("10. UNICODEDATA")
    print("=" * 60)

    # -------------------------------------------------------------
    # КАТЕГОРИЯ СИМВОЛА: category
    # -------------------------------------------------------------
    # unicodedata.category(char) — двухбуквенный код категории.
    # Основные:
    #   Lu — Letter uppercase (A, Б)
    #   Ll — Letter lowercase (a, б)
    #   Nd — Number decimal (0-9)
    #   P* — Punctuation (., !, ?)
    #   S* — Symbol ($, +, =, эмодзи)
    #   Zs — Space separator
    #   C* — Control (including \n, \t)
    print("  категории символов:")
    for ch in ["A", "a", "5", ".", " ", "\n", "😀", "中", "ж"]:
        cat = unicodedata.category(ch)
        name = unicodedata.name(ch, "?")
        print(f"    {ch!r:5} category={cat}  name={name}")

    # -------------------------------------------------------------
    # ИМЯ СИМВОЛА: name / lookup
    # -------------------------------------------------------------
    # unicodedata.name(char, default=None) — официальное имя.
    # unicodedata.lookup(name) — обратно (имя → символ).
    print(f"\n  name('A') = {unicodedata.name('A')!r}")
    print(f"  name('ж') = {unicodedata.name('ж')!r}")

    # Обратно:
    char = unicodedata.lookup("CYRILLIC SMALL LETTER ZHE")
    print(f"  lookup('CYRILLIC SMALL LETTER ZHE') = {char!r}")

    # -------------------------------------------------------------
    # НОРМАЛИЗАЦИЯ: normalize
    # -------------------------------------------------------------
    # Классическая проблема: «é» может быть в двух формах.
    #   NFC:  U+00E9 (один символ)
    #   NFD:  e + U+0301 (e + combining acute accent)
    # Визуально одинаковы, но '==' → False!
    é_nfc = "\u00e9"             # NFC: é
    é_nfd = "e\u0301"            # NFD: e + combining accent
    print(f"\n  визуально одинаковые é:")
    print(f"    NFC: {é_nfc!r} (len={len(é_nfc)})")
    print(f"    NFD: {é_nfd!r} (len={len(é_nfd)})")
    print(f"    равны? {é_nfc == é_nfd}  (False!)")

    # normalize решает:
    # NFC  — Canonical Composition (один символ, где возможно).
    # NFD  — Canonical Decomposition (разложить на базу + комбинирующие).
    # NFKC — «совместимое» сжатие (fi → f+i, ² → 2).
    # NFKD — «совместимое» разложение.
    print(f"\n  нормализация:")
    print(f"    NFC:  {unicodedata.normalize('NFC', é_nfd)!r} == {é_nfc!r}? "
          f"{unicodedata.normalize('NFC', é_nfd) == é_nfc}")
    print(f"    NFD:  {unicodedata.normalize('NFD', é_nfc)!r} == {é_nfd!r}? "
          f"{unicodedata.normalize('NFD', é_nfc) == é_nfd}")

    # -------------------------------------------------------------
    # «ОЧИСТКА» ТЕКСТА: убрать акценты
    # -------------------------------------------------------------
    # Классический приём: NFD разложит é на e+accent, потом
    # отфильтровать символы категории Mn (Mark nonspacing).
    def strip_accents(text: str) -> str:
        """Убрать диакритику (é → e, ñ → n)."""
        nfd = unicodedata.normalize("NFD", text)
        return "".join(
            ch for ch in nfd
            if unicodedata.category(ch) != "Mn"    # Mn = nonspacing mark
        )

    print(f"\n  strip_accents:")
    for text in ["café", "naïve", "résumé", "über", "Привет"]:
        print(f"    {text!r:12} → {strip_accents(text)!r}")

    # -------------------------------------------------------------
    # «СОВМЕСТИМАЯ» НОРМАЛИЗАЦИЯ: NFKC/NFKD
    # -------------------------------------------------------------
    # NFKC «схлопывает» визуально похожие, но разные символы.
    # Классика: «①» → «1», «²» → «2», «ﬁ» → «fi».
    # ОСТОРОЖНО: для «точного» сравнения НЕ используйте NFKC.
    #   NFKC может изменить данные (это «совместимое», а не
    #   «каноническое» преобразование).
    print("\n  NFKC (совместимое):")
    for s in ["①", "²", "ﬁ", "½"]:
        print(f"    {s!r} → {unicodedata.normalize('NFKC', s)!r}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: СРАВНЕНИЕ ИМЁН
    # -------------------------------------------------------------
    # Пользователь вводит «café» (NFC), а в БД «café» (NFD).
    # Без нормализации — не совпадает.
    def normalize_name(s: str) -> str:
        """Нормализовать для сравнения."""
        return unicodedata.normalize("NFC", s).strip().lower()

    a = "\u00e9"   # NFC é
    b = "e\u0301"  # NFD é
    print(f"\n  сравнение имён:")
    print(f"    без нормализации: {a == b}  (False)")
    print(f"    с NFC: {normalize_name(a) == normalize_name(b)}  (True)")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. «é» может быть 1 символом (NFC) или 2 (NFD) — они ВИЗУАЛЬНО
       одинаковы, но '==' False!
    2. normalize('NFC', s) — привести к одному виду (обычно NFC).
    3. strip_accents через NFD + фильтр Mn — убрать акценты.
    4. NFKC — «совместимое» (① → 1, ² → 2). ⚠️ Изменяет данные!
       Не используйте для сравнения/хранения.
    5. category(ch) — категория (Lu, Ll, Nd, P*, Zs, C*).
    6. name(ch) / lookup(name) — имя символа туда/обратно.
    7. Для сравнения пользовательских имён — NFC.
""")


# =====================================================================
# РАЗДЕЛ 11. VENV — ВИРТУАЛЬНЫЕ ОКРУЖЕНИЯ
# =====================================================================

def demo_venv() -> None:
    """
    venv — виртуальные окружения Python.

    ЗАЧЕМ:
      - Изоляция зависимостей проекта (у разных проектов — разные
        версии библиотек).
      - Не засорять системный Python.
      - Воспроизводимость (requirements.txt + venv).

    ОБЫЧНОЕ ИСПОЛЬЗОВАНИЕ (CLI):
      python -m venv .venv              — создать окружение.
      source .venv/bin/activate         — активировать (Unix).
      .venv\\Scripts\\activate            — активировать (Windows).
      pip install -r requirements.txt   — установить зависимости.
      deactivate                        — выйти.

    ПРОГРАММНОЕ (venv.EnvBuilder):
      - Создать venv из кода.
      - Полезно для инструментов (установщики, тесты).
    """
    print("\n" + "=" * 60)
    print("11. VENV")
    print("=" * 60)

    print("""
  ОБЫЧНОЕ ИСПОЛЬЗОВАНИЕ (CLI):

    Создание:
      python -m venv .venv

    Активация:
      source .venv/bin/activate         # Linux/macOS
      .venv\\Scripts\\activate            # Windows (cmd)
      .venv\\Scripts\\Activate.ps1        # Windows (PowerShell)

    Проверка:
      which python    # → .venv/bin/python
      pip list        # только пакеты venv

    Установка зависимостей:
      pip install -r requirements.txt

    Выход:
      deactivate

  ПРОГРАММНОЕ СОЗДАНИЕ:
""")

    # -------------------------------------------------------------
    # EnvBuilder — программное создание
    # -------------------------------------------------------------
    # venv.EnvBuilder(with_pip=True, system_site_packages=False, ...)
    # .create(env_dir) — создать окружение.
    #
    # В демо НЕ создаём (это медленно — 5-10 сек).
    # Показываем API.

    print("""    import venv
    builder = venv.EnvBuilder(
        with_pip=True,           # установить pip.
        system_site_packages=False, # НЕ видеть системные пакеты.
        clear=False,             # не удалять существующее.
        symlinks=True,           # использовать симлинки (Unix).
    )
    builder.create("./my_venv")  # создать окружение.
""")

    # -------------------------------------------------------------
    # СТРУКТУРА VENV
    # -------------------------------------------------------------
    print("""  СТРУКТУРА .venv (Linux):

    .venv/
    ├── bin/
    │   ├── python → /usr/bin/python3    (симлинк)
    │   ├── pip                          (скрипт)
    │   └── activate                     (скрипт активации)
    ├── lib/
    │   └── python3.X/
    │       └── site-packages/           (пакеты venv)
    └── pyvenv.cfg                       (конфиг)

  ВАЖНО:
    - venv НЕ «копирует» Python — только ссылается на системный.
    - Пакеты в site-packages ИЗОЛИРОВАНЫ от системных.
    - Активация меняет PATH — python/pip берутся из .venv.
""")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""  ВАЖНО:
    1. venv — часть stdlib (3.3+). Для старых версий — virtualenv (pip).
    2. НЕ коммитьте .venv в git! (.gitignore: .venv/)
    3. Коммитьте requirements.txt (или pyproject.toml).
    4. Для управления зависимостями — pip-tools, poetry, uv, pipenv.
    5. Один venv на проект — стандарт.
    6. В venv уже есть pip (с with_pip=True).
    7. «Активация» — только для удобства (PATH). Можно запускать
       .venv/bin/python script.py напрямую без активации.
""")


# =====================================================================
# РАЗДЕЛ 12. IMPORTLIB — ДИНАМИЧЕСКИЙ ИМПОРТ
# =====================================================================

def demo_importlib() -> None:
    """
    importlib — динамический импорт и интроспекция модулей.

    ЗАЧЕМ:
      - Импортировать модуль по имени (из строки).
      - Перезагрузить модуль (после изменений в REPL).
      - Плагины: загрузить по имени из конфига.
      - Интроспекция: какие атрибуты есть у модуля.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Плагин-системы (загрузка «<имя_плагина>»).
      - Динамический выбор реализации.
      - Инструменты (линтеры, тесты).
      - «Горячая перезагрузка» в dev-режиме.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Обычный импорт (`import foo`) — быстрее и безопаснее.
      - Динамический импорт из НЕДОВЕРЕННОГО ввода — RCE!
        (можно загрузить любой модуль).
    """
    print("\n" + "=" * 60)
    print("12. IMPORTLIB")
    print("=" * 60)

    # -------------------------------------------------------------
    # IMPORT_MODULE — ИМПОРТ ПО ИМЕНИ
    # -------------------------------------------------------------
    # importlib.import_module(name, package=None) —
    # импортировать модуль по строковому имени.
    # Эквивалент `import name`, но имя — переменная.
    json_module = importlib.import_module("json")
    print(f"  import_module('json') = {json_module}")
    print(f"  json.dumps({{'a': 1}}) = {json_module.dumps({'a': 1})!r}")

    # Вложенные модули:
    # import_module('xml.etree.ElementTree')
    et_module = importlib.import_module("xml.etree.ElementTree")
    print(f"\n  import_module('xml.etree.ElementTree') = {et_module}")

    # Относительный импорт (внутри пакета):
    # import_module('.utils', package='mypackage')
    # → импортирует mypackage.utils.

    # -------------------------------------------------------------
    # RELOAD — ПЕРЕЗАГРУЗИТЬ МОДУЛЬ
    # -------------------------------------------------------------
    # importlib.reload(module) — перезагрузить модуль.
    # Полезно: в REPL после правки файла.
    # НЕ используйте в проде — утечки/непредсказуемость.
    #
    # В демо НЕ вызываем (глобальный эффект).
    print("\n  reload(module) — перезагрузить (для REPL).")
    print("  В демо не вызываем.")

    # -------------------------------------------------------------
    # ИНТРОСПЕКЦИЯ МОДУЛЯ
    # -------------------------------------------------------------
    # После импорта — работа как с обычным модулем.
    print(f"\n  json.__name__ = {json_module.__name__!r}")
    print(f"  json.__file__ = {json_module.__file__!r}")
    print(f"  публичные атрибуты: "
          f"{[x for x in dir(json_module) if not x.startswith('_')][:5]}")

    # -------------------------------------------------------------
    # УТИЛИТЫ
    # -------------------------------------------------------------
    # importlib.import_module — основной API.
    # importlib.util.find_spec(name) — проверить, существует ли модуль.
    # importlib.util.module_from_spec(spec) — создать модуль вручную.
    # importlib.resources — доступ к ресурсам пакета (файлы внутри).
    # importlib.metadata — метаданные установленных пакетов.
    # find_spec — «есть ли такой модуль?»
    spec = importlib.util.find_spec("json")
    print(f"\n  find_spec('json') = {spec}")

    spec_missing = importlib.util.find_spec("nonexistent_module_xyz")
    print(f"  find_spec('nonexistent') = {spec_missing}")

    # -------------------------------------------------------------
    # importlib.resources — доступ к файлам внутри пакета
    # -------------------------------------------------------------
    # importlib.resources.files('package') — Traversable-путь
    # к ресурсам пакета.
    # Классика: шаблоны, конфиги, данные внутри пакета.
    # (Пример: пакет mypkg содержит templates/letter.txt.)
    print("\n  importlib.resources — доступ к файлам пакета:")
    print("    from importlib.resources import files")
    print("    data = (files('mypkg') / 'templates' / 'letter.txt').read_text()")

    # -------------------------------------------------------------
    # importlib.metadata — метаданные пакетов
    # -------------------------------------------------------------
    # Версия, автор, зависимости установленных пакетов.
    # Python 3.8+ (stdlib). Для старых — pip install importlib-metadata.
    try:
        from importlib import metadata
        version = metadata.version("pip")
        print(f"\n  importlib.metadata: pip {version}")
    except ImportError:
        print("\n  importlib.metadata недоступен (нужен 3.8+).")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ЗАГРУЗКА ПЛАГИНА
    # -------------------------------------------------------------
    # Классический паттерн: имя плагина из конфига →
    # динамический импорт → вызов «register()».
    #
    # config = {"plugin": "myplugin.handlers"}
    # module = importlib.import_module(config["plugin"])
    # handler = module.Handler()
    # handler.register()
    print("\n  плагин: import_module(plugin_name).Handler()")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""
  ВАЖНО:
    1. import_module(name) — импорт по строке.
    2. reload(module) — перезагрузить (для REPL, не в проде).
    3. find_spec(name) — проверить существование модуля.
    4. resources.files(pkg) — доступ к файлам внутри пакета.
    5. metadata.version('pkg') — версия установленного пакета.
    6. ⚠️ Динамический импорт из НЕДОВЕРЕННОГО ввода = RCE!
       Только из «своих» источников (конфиг, реестр плагинов).
""")


# =====================================================================
# РАЗДЕЛ 13. ATEXIT — CLEANUP ПРИ ВЫХОДЕ
# =====================================================================

def demo_atexit() -> None:
    """
    atexit — регистрация функций для вызова при выходе.

    ЗАЧЕМ:
      - Закрыть файлы/соединения, если не удалось через with.
      - Сохранить состояние (кеш, логи).
      - Освободить ресурсы (блокировки, temp-файлы).
      - Удалить временные данные.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Глобальные ресурсы, живущие весь процесс.
      - Cleanup, который не получается сделать через with/finally.
      - Логирование «в конце».

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Для ресурсов внутри функций — with/finally.
      - Для критичных данных — сохраняйте сразу, не в atexit.
        (atexit НЕ вызовется при SIGKILL, аварийном завершении).

    ВАЖНО:
      - Функции вызываются в ОБРАТНОМ порядке регистрации (LIFO).
      - НЕ вызываются при SIGKILL, os._exit().
      - Вызываются при sys.exit(), нормальном завершении,
        KeyboardInterrupt.
      - Не полагайтесь на atexit для важных данных.
    """
    print("\n" + "=" * 60)
    print("13. ATEXIT")
    print("=" * 60)

    # -------------------------------------------------------------
    # РЕГИСТРАЦИЯ
    # -------------------------------------------------------------
    # atexit.register(func, *args, **kwargs) — зарегистрировать.
    # Функция будет вызвана при выходе из процесса.
    #
    # Порядок: LIFO (последняя зарегистрированная — первая вызванная).
    # Это важно: если B зависит от A, регистрируйте A первой,
    # B — второй. Тогда при выходе B вызовется раньше A.

    cleanup_log: list = []

    def cleanup_a() -> None:
        cleanup_log.append("A")
        print("    [atexit] cleanup_a")

    def cleanup_b() -> None:
        cleanup_log.append("B")
        print("    [atexit] cleanup_b")

    def cleanup_with_args(label: str, value: int) -> None:
        cleanup_log.append(f"{label}={value}")
        print(f"    [atexit] cleanup_with_args({label!r}, {value})")

    # Регистрируем в порядке: a, b, with_args.
    # Вызываться будут в обратном порядке: with_args, b, a.
    atexit.register(cleanup_a)
    atexit.register(cleanup_b)
    atexit.register(cleanup_with_args, "count", 42)

    print("  зарегистрировано 3 функции (порядок вызова: LIFO)")

    # -------------------------------------------------------------
    # unregister — отменить
    # -------------------------------------------------------------
    # atexit.unregister(func) — отменить регистрацию.
    # Полезно: если функция стала не нужна, или регистрировали
    # несколько раз.
    # ВАЖНО: unregister сравнивает по САМОЙ функции (не по args).
    atexit.register(cleanup_a)   # регистрируем повторно
    atexit.unregister(cleanup_a)  # отменяем ВСЕ регистрации cleanup_a

    print("  cleanup_a зарегистрирован и отменён (unregister)")
    print("  при выходе вызовутся: cleanup_with_args, cleanup_b")

    # ВАЖНО: в демо мы НЕ хотим, чтобы cleanup_* реально вызывались
    # при выходе из скрипта (это создаст шум в других демо).
    # Отменим регистрации в конце функции.
    # (В реальном коде — не нужно.)

    # ... в демо: очистим регистрации в конце.
    # Но сначала покажем, что произойдёт — на практике:
    print("\n  (В реальном коде cleanup_* вызовутся при выходе.)")
    print("  (В демо — отменяем регистрации в конце функции.)")

    # Отменяем всё, что зарегистрировали.
    atexit.unregister(cleanup_b)
    atexit.unregister(cleanup_with_args)

    # -------------------------------------------------------------
    # КЛАССИЧЕСКИЕ ПРИМЕНЕНИЯ
    # -------------------------------------------------------------
    print("""
  КЛАССИЧЕСКИЕ ПРИМЕНЕНИЯ:

  1. Удалить временный файл при выходе:
       import atexit, os, tempfile
       tmp = tempfile.NamedTemporaryFile(delete=False).name
       atexit.register(os.remove, tmp)

  2. Закрыть «глобальное» соединение:
       conn = db.connect()
       atexit.register(conn.close)

  3. Сохранить статистику/лог:
       atexit.register(save_stats)

  4. Снять блокировку:
       lock.acquire()
       atexit.register(lock.release)
""")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""  ВАЖНО:
    1. atexit.register(func, *args, **kwargs) — регистрация.
    2. Порядок вызова — LIFO (обратный регистрации).
    3. НЕ вызывается при SIGKILL, os._exit(), segfault.
    4. ВЫЗЫВАЕТСЯ при sys.exit(), KeyboardInterrupt, нормальном выходе.
    5. НЕ полагайтесь на atexit для критичных данных!
       Сохраняйте сразу — тогда точно не потеряете.
    6. atexit.unregister(func) — отменить регистрацию.
    7. Не используйте для ресурсов внутри функций — with/finally.
    8. В многопоточности atexit — глобальный, для всего процесса.
""")


# =====================================================================
# РАЗДЕЛ 14. WEBBROWSER — ОТКРЫТЬ URL В БРАУЗЕРЕ
# =====================================================================

def demo_webbrowser() -> None:
    """
    webbrowser — открыть URL в системном браузере.

    ЗАЧЕМ:
      - Показать пользователю документацию/help.
      - Открыть локальный HTML (после генерации отчёта).
      - Авторизация через OAuth (открыть URL).
      - «Кликнуть» на ссылку в терминале.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - CLI-утилиты (открыть docs).
      - Десктоп-приложения.
      - Аутентификация через браузер.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Серверные приложения (нет браузера).
      - Автоматизация (используйте HTTP-клиент).

    ВАЖНО:
      - webbrowser.open() — «попробовать открыть» — может не сработать
        в headless-среде (вернёт False).
      - Не блокирует выполнение (браузер работает отдельно).
    """
    print("\n" + "=" * 60)
    print("14. WEBBROWSER")
    print("=" * 60)

    # -------------------------------------------------------------
    # ОСНОВНОЙ API
    # -------------------------------------------------------------
    # webbrowser.open(url, new=0, autoraise=True) —
    # открыть URL в браузере по умолчанию.
    # new:
    #   0 — в текущем окне (если возможно).
    #   1 — в новом окне.
    #   2 — в новой вкладке.
    # autoraise — поднять окно браузера.
    #
    # Возвращает True, если удалось, False — если нет.

    # В демо — НЕ вызываем (чтобы не открывать браузер).
    # Показываем API.
    print("  webbrowser.open('https://example.com') — открыть в браузере.")
    print("  (В демо НЕ вызываем.)")

    # -------------------------------------------------------------
    # OPEN_NEW_TAB / OPEN_NEW_WINDOW
    # -------------------------------------------------------------
    # webbrowser.open_new(url) — новая вкладка (если браузер поддерживает).
    # webbrowser.open_new_tab(url) — тоже новая вкладка.
    # webbrowser.open_new_window(url) — новое окно.
    print("\n  webbrowser.open_new('https://example.com')       — новая вкладка.")
    print("  webbrowser.open_new_window('https://example.com') — новое окно.")

    # -------------------------------------------------------------
    # GET — КОНТРОЛЛЕР БРАУЗЕРА
    # -------------------------------------------------------------
    # webbrowser.get(using='firefox') — получить контроллер
    # конкретного браузера.
    # Контроллер имеет .open(url), .open_new(url), .open_new_window(url).

    # В демо покажем, что вернёт get() — но НЕ открываем.
    try:
        # Попробуем получить «браузер по умолчанию».
        # На сервере (без браузера) может вернуть None/brocade.
        controller = webbrowser.get()
        print(f"\n  webbrowser.get() = {controller!r}")
    except webbrowser.Error as exc:
        print(f"\n  webbrowser.get() → {type(exc).__name__}: {exc}")

    # -------------------------------------------------------------
    # СПИСОК БРАУЗЕРОВ
    # -------------------------------------------------------------
    # webbrowser._tryorder — список «попробовать в порядке» (приватный).
    # В разных ОС разные браузеры.
    if hasattr(webbrowser, "_tryorder"):
        print(f"\n  _tryorder: {webbrowser._tryorder[:3]}...")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ОТКРЫТЬ ЛОКАЛЬНЫЙ HTML
    # -------------------------------------------------------------
    # Классика: сгенерировали HTML-отчёт — открыли в браузере.
    #
    #   import pathlib
    #   path = pathlib.Path("report.html").resolve()
    #   webbrowser.open(path.as_uri())   # file:///path/to/report.html
    #
    # ВАЖНО: локальный файл нужен как URI (file://),
    # а не просто путь.
    print("\n  для локального файла: webbrowser.open(Path('report.html').resolve().as_uri())")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    print("""  ВАЖНО:
    1. webbrowser.open(url) — открыть в браузере по умолчанию.
    2. new=0/1/2 — вкладка/окно/текущее.
    3. Возвращает True/False — может не сработать в headless-среде.
    4. Для локальных файлов — Path(...).resolve().as_uri().
    5. Не блокирует — браузер работает параллельно.
    6. На сервере без GUI — False (ожидаемо).
    7. Для OAuth: open(url) → пользователь входит →
       redirect на localhost → ловите callback.
""")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """Прогоняет все демонстрации подряд."""
    print("=" * 60)
    print("ИНСТРУМЕНТЫ РАЗРАБОТЧИКА — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    demo_configparser()
    demo_tomllib()
    demo_typing()
    demo_contextlib()
    demo_uuid()
    demo_difflib()
    demo_textwrap()
    demo_shlex()
    demo_ipaddress()
    demo_unicodedata()
    demo_venv()
    demo_importlib()
    demo_atexit()
    demo_webbrowser()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
