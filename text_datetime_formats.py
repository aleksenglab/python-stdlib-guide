# -*- coding: utf-8 -*-
"""
====================================================================
ТЕКСТ, ДАТА И ВРЕМЯ В PYTHON — ПОДРОБНЫЙ РАЗБОР
====================================================================

Семь модулей стандартной библиотеки:

  1. re                       — регулярные выражения
  2. string                   — строковые константы и шаблоны
  3. datetime                 — дата и время (основной модуль)
  4. time                     — низкоуровневая работа со временем
  5. json                     — сериализация в JSON / из JSON
  6. csv                      — чтение и запись CSV
  7. xml.etree.ElementTree    — разбор и генерация XML

Для каждой функции: ЧТО делает, ЗАЧЕМ нужна, КОГДА применять.

Запуск:
    python text_time_demo.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------

import re
# re — регулярные выражения. Поиск, замена, разбор текста по шаблону.

import string
# string — строковые константы (ascii_letters, digits, punctuation)
# и утилиты (capwords, Template).

from datetime import (
    date,          # дата (год, месяц, день)
    time,          # время (час, минута, секунда, микросекунда)
    datetime,      # дата + время вместе
    timedelta,     # разница между датами/временами
    timezone,      # часовой пояс (UTC, смещения)
    timezone as tz,  # алиас для краткости
)
import time as time_module
# time — низкоуровневый модуль (не путать с datetime.time!).
# Работает с Unix-временем, sleep, perf_counter.
# Алиас time_module, чтобы не конфликтовать с datetime.time.

import json
# json — сериализация/десериализация JSON.

import csv
# csv — чтение/запись CSV-файлов.

import xml.etree.ElementTree as ET
# ET — разбор и генерация XML. Стандартный и самый простой
# XML-парсер в Python.

from pathlib import Path
# Path — для работы с временными файлами в демо.

import tempfile
# Временные директории/файлы для демо CSV и XML.


# =====================================================================
# РАЗДЕЛ 1. МОДУЛЬ RE — РЕГУЛЯРНЫЕ ВЫРАЖЕНИЯ
# =====================================================================

def demo_re_basic() -> None:
    """
    re — регулярные выражения: поиск, замена, разбор текста.

    ЗАЧЕМ:
      Когда строковых методов (find, replace, split) не хватает:
      поиск по шаблону, извлечение групп, валидация формата.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Валидация: email, телефон, дата, номер карты.
      - Извлечение данных из текста (лог-файлы, HTML, конфиги).
      - Массовая замена по шаблону.
      - Разбор неструктурированного текста.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Разбор HTML/XML — есть специализированные парсеры.
      - Сложные вложенные структуры (JSON, SQL) — свои парсеры.
      - Если хватает str.split / str.startswith — используйте их.
    """
    print("\n" + "=" * 60)
    print("1. МОДУЛЬ RE")
    print("=" * 60)

    # -------------------------------------------------------------
    # ОСНОВНЫЕ ФУНКЦИИ ПОИСКА
    # -------------------------------------------------------------

    text = "Мой телефон: +7 (999) 123-45-67, email: ivan@example.com"

    # re.search(pattern, string) — найти ПЕРВОЕ совпадение где угодно.
    # Возвращает Match-объект или None.
    m = re.search(r"\d+", text)
    print(f"\n  re.search(r'\\d+', ...) = {m.group() if m else None}")

    # re.match(pattern, string) — совпадение ТОЛЬКО с начала строки!
    # В отличие от search, ищет только в начале.
    m = re.match(r"\d+", text)
    print(f"  re.match(r'\\d+', ...)  = {m.group() if m else None}  (None — не с начала)")

    # re.fullmatch(pattern, string) — совпадение СО ВСЕЙ строкой.
    # Полезно для валидации: «строка должна быть ровно такой-то».
    m = re.fullmatch(r"\d+", "12345")
    print(f"  re.fullmatch(r'\\d+', '12345') = {m.group() if m else None}")
    m = re.fullmatch(r"\d+", "123abc")
    print(f"  re.fullmatch(r'\\d+', '123abc') = {m.group() if m else None}  (None)")

    # re.findall(pattern, string) — список ВСЕХ совпадений.
    # Возвращает список строк (или кортежей, если есть группы).
    numbers = re.findall(r"\d+", text)
    print(f"  re.findall(r'\\d+', ...) = {numbers}")

    # re.finditer(pattern, string) — итератор Match-объектов.
    # Полезен, когда нужны позиции и группы каждого совпадения.
    print("  re.finditer(r'\\d+'):")
    for m in re.finditer(r"\d+", text):
        print(f"    '{m.group()}' на позиции {m.start()}-{m.end()}")

    # -------------------------------------------------------------
    # ГРУППЫ (capturing groups)
    # -------------------------------------------------------------

    # Скобки (...) создают ГРУППУ — часть шаблона, которую можно
    # извлечь отдельно через .group(n) или .groups().
    # Именованные группы (?P<name>...) — доступ по имени.
    pattern = r"(?P<country>\+\d+)\s*\((?P<code>\d+)\)\s*(?P<num>[\d-]+)"
    m = re.search(pattern, text)
    if m:
        print(f"\n  разбор телефона:")
        print(f"    всё: {m.group()}")
        print(f"    страна: {m.group('country')}")
        print(f"    код: {m.group('code')}")
        print(f"    номер: {m.group('num')}")
        print(f"    groups(): {m.groups()}")
        print(f"    groupdict(): {m.groupdict()}")

    # -------------------------------------------------------------
    # ЗАМЕНА
    # -------------------------------------------------------------

    # re.sub(pattern, repl, string) — заменить ВСЕ совпадения.
    # repl может быть строкой (с \1, \2 для групп) или функцией.
    result = re.sub(r"\d", "*", text)
    print(f"\n  re.sub(r'\\d', '*', ...) = {result}")

    # Замена с функцией — для динамической обработки.
    result = re.sub(r"\d+", lambda m: str(int(m.group()) * 2), text)
    print(f"  re.sub с функцией (×2): {result}")

    # re.subn — то же, но возвращает (новая_строка, число_замен).
    new, count = re.subn(r"\d", "*", text)
    print(f"  re.subn: {count} замен")

    # -------------------------------------------------------------
    # РАЗБИЕНИЕ
    # -------------------------------------------------------------

    # re.split(pattern, string) — разделить по шаблону.
    parts = re.split(r"[,;\s]+", "a, b; c   d")
    print(f"\n  re.split(по разделителям) = {parts}")

    # -------------------------------------------------------------
    # ФЛАГИ (flags)
    # -------------------------------------------------------------
    # re.IGNORECASE (re.I) — регистронезависимый поиск.
    # re.MULTILINE (re.M)  — ^ и $ работают по строкам.
    # re.DOTALL (re.S)     — . включает \n.
    # re.VERBOSE (re.X)    — пробелы и # в шаблоне игнорируются
    #                        (для читаемых многострочных паттернов).
    print(f"\n  re.I (регистронезависимо): "
          f"{re.findall(r'python', 'Python PYTHON python', re.I)}")

    # -------------------------------------------------------------
    # СОЗДАНИЕ ПАТТЕРНА: re.compile
    # -------------------------------------------------------------
    # Если паттерн используется несколько раз — скомпилируйте
    # его один раз. Это быстрее (не парсится заново).
    # У объекта Pattern есть те же методы: .search(), .sub(), .findall().
    phone_re = re.compile(r"\+?\d[\d\s()-]{7,}\d")
    phones = phone_re.findall("Звоните: +7 (999) 123-45-67 или 8 800 555-35-35")
    print(f"\n  re.compile + findall: {phones}")

    # -------------------------------------------------------------
    # ЖАДНЫЕ И НЕЖАДНЫЕ КВАНТОРЫ
    # -------------------------------------------------------------
    # *  +  ?  {n}       — жадные (берут максимум).
    # *? +? ?? {n,m}?    — нежадные (берут минимум).
    html = "<b>жирный</b> и <i>курсив</i>"
    greedy = re.findall(r"<.*>", html)         # всё внутри одной группы
    lazy = re.findall(r"<.*?>", html)          # каждая пара тегов отдельно
    print(f"\n  жадный <.*>     = {greedy}")
    print(f"  нежадный <.*?>  = {lazy}")


# =====================================================================
# РАЗДЕЛ 2. МОДУЛЬ STRING — СТРОКОВЫЕ КОНСТАНТЫ И ШАБЛОНЫ
# =====================================================================

def demo_string() -> None:
    """
    string — строковые константы и утилиты.

    ЗАЧЕМ:
      Готовые наборы символов (буквы, цифры, пунктуация) —
      не нужно каждый раз писать их вручную.
    """
    print("\n" + "=" * 60)
    print("2. МОДУЛЬ STRING")
    print("=" * 60)

    # -------------------------------------------------------------
    # КОНСТАНТЫ
    # -------------------------------------------------------------

    # string.ascii_letters — все ASCII-буквы: a-zA-Z.
    print(f"\n  ascii_letters (len) = {len(string.ascii_letters)}")

    # string.ascii_lowercase / ascii_uppercase — только нижний/верхний регистр.
    print(f"  ascii_lowercase = {string.ascii_lowercase[:10]}...")
    print(f"  ascii_uppercase = {string.ascii_uppercase[:10]}...")

    # string.digits — цифры '0'..'9'.
    print(f"  digits          = {string.digits}")

    # string.hexdigits — шестнадцатеричные цифры 0-9a-fA-F.
    print(f"  hexdigits       = {string.hexdigits}")

    # string.octdigits — восьмеричные 0-7.
    print(f"  octdigits       = {string.octdigits}")

    # string.punctuation — все знаки пунктуации.
    print(f"  punctuation     = {string.punctuation}")

    # string.whitespace — пробелы, табы, переводы строк.
    print(f"  whitespace      = {repr(string.whitespace)}")

    # string.printable — всё, что можно напечатать.
    print(f"  printable (len) = {len(string.printable)}")

    # -------------------------------------------------------------
    # УТИЛИТЫ
    # -------------------------------------------------------------

    # string.capwords(s, sep=None) — сделать каждое слово с большой буквы.
    # Эквивалент ' '.join(w.capitalize() for w in s.split()).
    print(f"\n  capwords('hello world') = {string.capwords('hello world')}")

    # string.Template — простая подстановка через $name.
    # Безопаснее, чем .format() или %, для пользовательских шаблонов
    # (не позволяет выполнить произвольный код).
    t = string.Template("Привет, $name! Тебе $age лет.")
    print(f"  Template: {t.substitute(name='Иван', age=30)}")

    # substitute безопасно: если передать словарь с лишним ключом,
    # он просто проигнорируется. Если не хватает — KeyError.
    # safe_substitute — не падает при отсутствии ключа.
    t2 = string.Template("Hello, $name! $missing")
    print(f"  safe_substitute: {t2.safe_substitute(name='Иван')}")


# =====================================================================
# РАЗДЕЛ 3. МОДУЛЬ DATETIME — ДАТА И ВРЕМЯ
# =====================================================================

def demo_datetime() -> None:
    """
    datetime — работа с датой и временем.

    Четыре основных класса:
      date      — год, месяц, день (без времени).
      time      — час, минута, секунда, микросекунда (без даты).
      datetime  — дата + время вместе.
      timedelta — разница между датами/временами.

    ЗАЧЕМ:
      Работа с датами, расчёты интервалов, парсинг и форматирование.

    ВАЖНО:
      Различайте NAIVE (без таймзоны) и AWARE (с таймзоной) datetime.
      Для реальных проектов используйте AWARE (с timezone.utc).
      Для сложных задач с таймзонами — библиотека zoneinfo (3.9+)
      или dateutil.
    """
    print("\n" + "=" * 60)
    print("3. МОДУЛЬ DATETIME")
    print("=" * 60)

    # -------------------------------------------------------------
    # СОЗДАНИЕ ОБЪЕКТОВ
    # -------------------------------------------------------------

    # date(year, month, day) — только дата.
    d = date(2026, 12, 15)
    print(f"\n  date(2026, 12, 15)     = {d}")
    print(f"    year={d.year}, month={d.month}, day={d.day}")
    print(f"    weekday() = {d.weekday()}  (0=пн, 6=вс)")
    print(f"    isoweekday() = {d.isoweekday()}  (1=пн, 7=вс)")

    # time(hour, minute, second, microsecond) — только время.
    t = time(14, 30, 45)
    print(f"\n  time(14, 30, 45)       = {t}")
    print(f"    hour={t.hour}, minute={t.minute}, second={t.second}")

    # datetime(year, month, day, hour, minute, second) — всё вместе.
    dt = datetime(2026, 12, 15, 14, 30, 45)
    print(f"\n  datetime(2026,12,15,14,30,45) = {dt}")

    # now() — текущее локальное время.
    # utcnow() — устарел с 3.12! Используйте now(timezone.utc).
    now = datetime.now()
    print(f"  datetime.now()         = {now}")
    print(f"  datetime.now(UTC)      = {datetime.now(tz.utc)}")

    # fromtimestamp / timestamp — работа с Unix-временем (секунды с 1970).
    ts = 1700000000
    print(f"\n  fromtimestamp({ts}) = {datetime.fromtimestamp(ts)}")
    print(f"  dt.timestamp()         = {dt.timestamp():.0f}")

    # fromisoformat / isoformat — работа со строкой ISO 8601.
    # ISO 8601: 'YYYY-MM-DDTHH:MM:SS' — стандартный обменный формат.
    iso = "2026-12-15T14:30:45"
    dt2 = datetime.fromisoformat(iso)
    print(f"\n  fromisoformat('{iso}') = {dt2}")
    print(f"  .isoformat()           = {dt.isoformat()}")

    # -------------------------------------------------------------
    # ФОРМАТИРОВАНИЕ (strftime) И ПАРСИНГ (strptime)
    # -------------------------------------------------------------

    # strftime(format) — форматировать datetime в строку.
    # Основные коды:
    #   %Y — год (4 цифры)          %m — месяц (01-12)
    #   %d — день (01-31)           %H — час (00-23)
    #   %M — минута (00-59)         %S — секунда (00-59)
    #   %a — день недели (кратко)   %A — день недели (полностью)
    #   %b — месяц (кратко)         %B — месяц (полностью)
    #   %j — день года (001-366)    %z — таймзона (+0300)
    #   %Z — имя таймзоны (UTC)
    print(f"\n  strftime('%Y-%m-%d %H:%M:%S') = {dt.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  strftime('%d.%m.%Y')          = {dt.strftime('%d.%m.%Y')}")
    print(f"  strftime('%A, %B %d, %Y')     = {dt.strftime('%A, %B %d, %Y')}")

    # strptime(string, format) — распарсить строку в datetime.
    # Формат ДОЛЖЕН точно соответствовать строке.
    parsed = datetime.strptime("15.12.2026 14:30", "%d.%m.%Y %H:%M")
    print(f"  strptime('15.12.2026 14:30') = {parsed}")

    # -------------------------------------------------------------
    # TIMEDELTA — РАЗНИЦА МЕЖДУ ДАТАМИ
    # -------------------------------------------------------------

    # timedelta(days=, hours=, minutes=, seconds=, microseconds=)
    # Создаём интервал.
    delta = timedelta(days=5, hours=3, minutes=30)
    print(f"\n  timedelta(days=5, hours=3, minutes=30) = {delta}")
    print(f"    total_seconds() = {delta.total_seconds()}")

    # Арифметика дат:
    #   datetime + timedelta = datetime
    #   datetime - datetime  = timedelta
    future = dt + delta
    print(f"\n  dt + delta = {future}")

    past = dt - timedelta(days=30)
    print(f"  dt - 30 дней = {past}")

    diff = future - dt
    print(f"  (future - dt) = {diff}")
    print(f"    .days = {diff.days}, .seconds = {diff.seconds}")

    # -------------------------------------------------------------
    # ЗАМЕНА ПОЛЕЙ: replace
    # -------------------------------------------------------------
    # datetime НЕИЗМЕНЯЕМ! Для «изменения» — replace() создаёт новый.
    dt_new = dt.replace(year=2027, month=1, day=1)
    print(f"\n  dt.replace(year=2027, month=1, day=1) = {dt_new}")
    print(f"  dt не изменился: {dt}")

    # -------------------------------------------------------------
    # ТАЙМЗОНЫ
    # -------------------------------------------------------------

    # timezone(timedelta) — фиксированное смещение от UTC.
    msk = tz(timedelta(hours=3))
    print(f"\n  timezone(hours=3) = {msk}")

    # datetime с таймзоной — «aware» datetime.
    dt_aware = datetime(2026, 12, 15, 14, 30, tzinfo=msk)
    print(f"  aware datetime = {dt_aware}")
    print(f"    .tzinfo = {dt_aware.tzinfo}")

    # astimezone(tz) — перевести в другую таймзону.
    dt_utc = dt_aware.astimezone(tz.utc)
    print(f"  .astimezone(UTC) = {dt_utc}")

    # ВАЖНО: НЕ сравнивайте naive и aware datetime — TypeError.
    # Всегда используйте aware для реальных проектов.

    # -------------------------------------------------------------
    # СРАВНЕНИЕ И СОРТИРОВКА
    # -------------------------------------------------------------
    # datetime можно сравнивать и сортировать «как числа».
    d1 = datetime(2026, 1, 1)
    d2 = datetime(2026, 12, 15)
    print(f"\n  d1 < d2? {d1 < d2}")
    dates = [d2, d1, datetime(2026, 6, 15)]
    print(f"  sorted: {[d.date().isoformat() for d in sorted(dates)]}")


# =====================================================================
# РАЗДЕЛ 4. МОДУЛЬ TIME — НИЗКОУРОВНЕВАЯ РАБОТА СО ВРЕМЕНЕМ
# =====================================================================

def demo_time() -> None:
    """
    time — низкоуровневый модуль времени.

    ЗАЧЕМ:
      - Unix-время (секунды с 1970-01-01 UTC).
      - Замер производительности (perf_counter).
      - Паузы (sleep).
      - Структурированное время (struct_time).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Когда нужны именно секунды Unix (timestamp).
      - Для бенчмарков и замеров времени выполнения.
      - Для sleep.
      - Для парсинга/форматирования времени в C-стиле.

    ОТЛИЧИЕ ОТ DATETIME:
      time работает с «сырыми» секундами и struct_time.
      datetime — удобнее для календарных расчётов и работы с датами.
    """
    print("\n" + "=" * 60)
    print("4. МОДУЛЬ TIME")
    print("=" * 60)

    # -------------------------------------------------------------
    # ТЕКУЩЕЕ ВРЕМЯ
    # -------------------------------------------------------------

    # time.time() — Unix-время: секунды с 1970-01-01 UTC (float).
    # Классический способ получить timestamp.
    ts = time_module.time()
    print(f"\n  time.time() = {ts:.4f}")

    # time.time_ns() — то же в наносекундах (int).
    print(f"  time.time_ns() = {time_module.time_ns()}")

    # time.ctime(secs) — «человеческое» время строкой.
    print(f"  time.ctime() = {time_module.ctime()}")

    # time.localtime(secs) / gmtime(secs) — struct_time.
    # struct_time — named tuple с полями:
    #   tm_year, tm_mon, tm_mday, tm_hour, tm_min, tm_sec,
    #   tm_wday (0=пн), tm_yday (день года), tm_isdst (летнее время).
    st = time_module.localtime()
    print(f"  localtime: {st.tm_year}-{st.tm_mon:02d}-{st.tm_mday:02d} "
          f"{st.tm_hour:02d}:{st.tm_min:02d}:{st.tm_sec:02d}")
    print(f"  weekday: {st.tm_wday}  (0=пн)")

    # mktime(struct_time) — обратно в Unix-время.
    print(f"  mktime(localtime) = {time_module.mktime(st):.0f}")

    # strftime / strptime — как в datetime, но для struct_time.
    print(f"  strftime('%Y-%m-%d', st) = "
          f"{time_module.strftime('%Y-%m-%d', st)}")

    # -------------------------------------------------------------
    # ПАУЗЫ
    # -------------------------------------------------------------

    # time.sleep(seconds) — усыпить программу.
    # seconds может быть float: 0.5 = 500мс.
    print("\n  sleep(0.1) — ждём 100мс...")
    time_module.sleep(0.1)
    print("  ...проснулись")

    # -------------------------------------------------------------
    # ЗАМЕР ПРОИЗВОДИТЕЛЬНОСТИ
    # -------------------------------------------------------------

    # time.perf_counter() — МОНОТОННЫЙ высокоточный счётчик.
    # Идеален для замеров длительности: не зависит от системного
    # времени, не «прыгает» при переводе часов.
    # ВАЖНО: не для абсолютного времени, только для разницы!
    t0 = time_module.perf_counter()
    # Имитируем работу.
    total = sum(i * i for i in range(100_000))
    t1 = time_module.perf_counter()
    print(f"\n  perf_counter: {t1 - t0:.6f} сек (сумма = {total})")

    # time.monotonic() — монотонное время (не обязательно высокоточное).
    # Для таймаутов, а не для точных замеров.
    t0 = time_module.monotonic()
    time_module.sleep(0.05)
    t1 = time_module.monotonic()
    print(f"  monotonic (после sleep 50мс): {t1 - t0:.4f} сек")

    # time.process_time() — CPU-время процесса (без sleep).
    # Полезно, чтобы измерить именно вычисления.
    t0 = time_module.process_time()
    sum(range(100_000))
    t1 = time_module.process_time()
    print(f"  process_time: {t1 - t0:.6f} сек (только CPU)")

    # time.thread_time() — CPU-время текущего потока.
    print(f"  thread_time() = {time_module.thread_time():.4f}")


# =====================================================================
# РАЗДЕЛ 5. МОДУЛЬ JSON — СЕРИАЛИЗАЦИЯ
# =====================================================================

def demo_json() -> None:
    """
    json — сериализация в JSON и обратно.

    ЗАЧЕМ:
      Обмен данными между приложениями (HTTP API, конфиги,
      хранение структурированных данных).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - REST API запросы/ответы.
      - Конфигурационные файлы.
      - Хранение небольших структурированных данных.
      - Обмен между сервисами на разных языках.

    НЕ ИСПОЛЬЗОВАТЬ:
      - Для бинарных данных (используйте pickle/msgpack/protobuf).
      - Для больших объёмов (лучше база данных).
      - Для данных с датами — нужна своя сериализация (или ISO-строки).
    """
    print("\n" + "=" * 60)
    print("5. МОДУЛЬ JSON")
    print("=" * 60)

    # -------------------------------------------------------------
    # СЕРИАЛИЗАЦИЯ: dumps / dump
    # -------------------------------------------------------------

    data = {
        "name": "Иван",
        "age": 30,
        "active": True,
        "score": 95.5,
        "tags": ["python", "sql"],
        "address": {"city": "Москва", "zip": "101000"},
        "note": None,
    }

    # json.dumps(obj) — Python → JSON-строка.
    s_min = json.dumps(data)
    print(f"\n  dumps по умолчанию: {s_min[:70]}...")

    # ensure_ascii=False — НЕ экранировать кириллицу.
    # По умолчанию True: 'Иван' → '\u0418\u0432\u0430\u043d'.
    print(f"  ensure_ascii=False: "
          f"{json.dumps(data, ensure_ascii=False)[:70]}...")

    # indent=N — красиво отформатировать (с переносами).
    # indent=2 — 2 пробела на уровень.
    pretty = json.dumps(data, ensure_ascii=False, indent=2)
    print(f"\n  indent=2:\n{pretty}")

    # sort_keys=True — отсортировать ключи по алфавиту.
    # Полезно для стабильного вывода (git diff).
    print(f"\n  sort_keys=True: "
          f"{json.dumps({'b': 2, 'a': 1}, sort_keys=True)}")

    # separators=(",", ":") — компактный JSON без пробелов.
    # Для тел HTTP-запросов.
    print(f"  separators=(',', ':'): "
          f"{json.dumps(data, separators=(',', ':'), ensure_ascii=False)}")

    # -------------------------------------------------------------
    # ДЕСЕРИАЛИЗАЦИЯ: loads / load
    # -------------------------------------------------------------

    # json.loads(s) — JSON-строка → Python.
    parsed = json.loads(s_min)
    print(f"\n  loads: name={parsed['name']!r}, age={parsed['age']}")

    # -------------------------------------------------------------
    # ФАЙЛЫ: dump / load
    # -------------------------------------------------------------

    # json.dump(obj, file) — записать в открытый файл.
    # json.load(file) — прочитать из файла.
    # ВАЖНО: encoding="utf-8" обязателен для кириллицы!
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "data.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        print(f"\n  файл: users={loaded['name']}, "
              f"tags={loaded['tags']}")

    # -------------------------------------------------------------
    # НЕСЕРИАЛИЗУЕМЫЕ ОБЪЕКТЫ: default
    # -------------------------------------------------------------

    # По умолчанию json не сериализует: datetime, Decimal, set, bytes,
    # пользовательские классы. Решение — функция default=.
    class User:
        def __init__(self, name, age):
            self.name, self.age = name, age

    def default_serializer(obj):
        if isinstance(obj, User):
            return {"__type__": "User", "name": obj.name, "age": obj.age}
        if isinstance(obj, set):
            return sorted(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, bytes):
            return obj.decode("utf-8", errors="replace")
        raise TypeError(f"Объект {type(obj).__name__} не сериализуется")

    data2 = {
        "user": User("Мария", 25),
        "tags": {"admin", "active"},
        "created": datetime(2026, 12, 15),
        "note": b"hello",
    }
    s = json.dumps(data2, default=default_serializer, ensure_ascii=False, indent=2)
    print(f"\n  default=... (свои классы):\n{s}")

    # -------------------------------------------------------------
    # ОБРАБОТКА ОШИБОК
    # -------------------------------------------------------------

    # json.JSONDecodeError — при некорректном JSON.
    try:
        json.loads('{"name": "Иван",}')  # лишняя запятая
    except json.JSONDecodeError as exc:
        print(f"\n  JSONDecodeError: {exc.msg}")
        print(f"  строка {exc.lineno}, колонка {exc.colno}, поз {exc.pos}")

    # -------------------------------------------------------------
    # СООТВЕТСТВИЕ ТИПОВ
    # -------------------------------------------------------------
    # Python          JSON
    # dict            object
    # list, tuple     array (tuple вернётся как list!)
    # str             string
    # int             number
    # float           number
    # True / False    true / false
    # None            null


# =====================================================================
# РАЗДЕЛ 6. МОДУЛЬ CSV — ЧТЕНИЕ И ЗАПИСЬ CSV
# =====================================================================

def demo_csv() -> None:
    """
    csv — чтение и запись CSV-файлов.

    ЗАЧЕМ:
      CSV — универсальный обменный формат для табличных данных:
      Excel, Google Sheets, базы данных, отчёты.

    ВАЖНО:
      Не используйте ручной split(',') — сломается на кавычках,
      запятых внутри полей, переводах строк. Используйте csv.
    """
    print("\n" + "=" * 60)
    print("6. МОДУЛЬ CSV")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmp:
        # -------------------------------------------------------------
        # ЗАПИСЬ: csv.writer
        # -------------------------------------------------------------

        path = Path(tmp) / "users.csv"

        rows = [
            ["id", "name", "age", "city"],
            [1, "Иван", 30, "Москва"],
            [2, "Мария", 25, "Санкт-Петербург"],
            [3, 'Пётр "Великий"', 40, "Казань, Татарстан"],
        ]

        # ВАЖНО: newline="" — обязательно при работе с csv!
        # Иначе на Windows появятся двойные переводы строк.
        # encoding="utf-8" — для кириллицы.
        with open(path, "w", encoding="utf-8", newline="") as f:
            # csv.writer(file, delimiter=, quoting=, ...)
            # delimiter="," — разделитель (по умолчанию).
            # quotechar='"' — символ кавычек.
            # quoting=csv.QUOTE_MINIMAL — кавычки только когда нужно
            #   (есть разделитель, кавычки или перевод строки внутри).
            # lineterminator="\n" — чтобы было одинаково на всех ОС.
            writer = csv.writer(f, lineterminator="\n")
            # writerows(rows) — записать все строки разом.
            # Можно и в цикле: writer.writerow(row) для каждой.
            writer.writerows(rows)

        print(f"  записано {len(rows)} строк в {path.name}")

        # -------------------------------------------------------------
        # ЧТЕНИЕ: csv.reader
        # -------------------------------------------------------------

        with open(path, "r", encoding="utf-8", newline="") as f:
            # csv.reader(file, delimiter=, quotechar=, ...) — итератор.
            # Каждая итерация — список строк.
            reader = csv.reader(f)
            # Пропускаем заголовок.
            header = next(reader)
            print(f"  заголовок: {header}")
            print("  строки:")
            for row in reader:
                print(f"    {row}")

        # -------------------------------------------------------------
        # DictReader / DictWriter — работа со словарями
        # -------------------------------------------------------------
        # Удобнее, чем обычные reader/writer: доступ по имени колонки,
        # а не по индексу.

        path2 = Path(tmp) / "users_dict.csv"
        fieldnames = ["id", "name", "age", "city"]

        # DictWriter — запись.
        with open(path2, "w", encoding="utf-8", newline="") as f:
            # fieldnames — список колонок (обязательно).
            # restval — что писать, если ключа нет в словаре.
            # extrasaction="raise" — что делать с лишними ключами:
            #   'raise' — ошибка, 'ignore' — пропустить.
            writer = csv.DictWriter(f, fieldnames=fieldnames,
                                    lineterminator="\n")
            # writeheader() — записать строку заголовков.
            writer.writeheader()
            # writerow(dict) — записать строку по словарю.
            writer.writerow({"id": 1, "name": "Иван", "age": 30, "city": "Москва"})
            writer.writerow({"id": 2, "name": "Мария", "age": 25, "city": "СПб"})

        # DictReader — чтение.
        with open(path2, "r", encoding="utf-8", newline="") as f:
            # DictReader — итератор словарей.
            # По умолчанию ключи берутся из первой строки.
            reader = csv.DictReader(f)
            print("\n  DictReader:")
            for row in reader:
                print(f"    {dict(row)}")

        # -------------------------------------------------------------
        # НАСТРОЙКИ ДИАЛЕКТА
        # -------------------------------------------------------------
        # В разных странах CSV разный:
        #   Excel в русской локали: разделитель ";"
        #   Excel в английской: ","
        #   TSV: "\t"
        #
        # Классический пример — Excel с ";" как разделителем.
        path3 = Path(tmp) / "excel.csv"
        with open(path3, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=";", lineterminator="\n")
            writer.writerow(["a", "b", "c"])
            writer.writerow(["1,5", "2,5", "3,5"])   # запятые внутри!
        with open(path3, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f, delimiter=";")
            print("\n  с разделителем ';':")
            for row in reader:
                print(f"    {row}")

        # -------------------------------------------------------------
        # СВОЙ ДИАЛЕКТ: csv.register_dialect
        # -------------------------------------------------------------
        # Если настроек много и они повторяются, можно
        # зарегистрировать свой диалект.
        csv.register_dialect(
            "excel_ru",
            delimiter=";",
            quotechar='"',
            quoting=csv.QUOTE_MINIMAL,
        )
        with open(path3, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, dialect="excel_ru")
            writer.writerow(["a", "b"])
        print("  зарегистрирован диалект 'excel_ru'")


# =====================================================================
# РАЗДЕЛ 7. XML.ETREE.ELEMENTTREE — РАЗБОР И ГЕНЕРАЦИЯ XML
# =====================================================================

def demo_xml() -> None:
    """
    xml.etree.ElementTree — работа с XML.

    ЗАЧЕМ:
      Разбор XML-документов (конфиги, RSS, SOAP, обмен данными)
      и генерация XML.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Чтение XML-конфигов (pom.xml, .csproj, etc.).
      - Работа с RSS/Atom.
      - Генерация простого XML.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Для сложного XML с namespaces и XSD-валидацией —
        лучше lxml (сторонний).
      - Для HTML — BeautifulSoup, lxml.html.
    """
    print("\n" + "=" * 60)
    print("7. XML.ETREE.ELEMENTTREE")
    print("=" * 60)

    # -------------------------------------------------------------
    # СОЗДАНИЕ XML: Element / SubElement / tostring
    # -------------------------------------------------------------

    # Element(tag, attrib={...}, text=...) — создать элемент.
    # attrib — словарь атрибутов, text — текстовое содержимое.
    root = ET.Element("catalog")

    # SubElement(parent, tag, attrib={...}) — создать дочерний элемент.
    # Автоматически прикрепляет его к parent.
    book1 = ET.SubElement(root, "book", {
        "id": "1",
        "lang": "ru",
    })
    # text элемента — содержимое между тегами.
    title1 = ET.SubElement(book1, "title")
    title1.text = "Война и мир"

    author1 = ET.SubElement(book1, "author")
    author1.text = "Лев Толстой"

    year1 = ET.SubElement(book1, "year")
    year1.text = "1869"

    # Второй элемент.
    book2 = ET.SubElement(root, "book", {"id": "2", "lang": "en"})
    ET.SubElement(book2, "title").text = "1984"
    ET.SubElement(book2, "author").text = "George Orwell"
    ET.SubElement(book2, "year").text = "1949"

    # ElementTree(element) — обёртка для сериализации.
    # У неё есть .write(), .getroot().
    tree = ET.ElementTree(root)

    # tostring(element, encoding=, xml_declaration=) — в строку.
    # encoding="unicode" — строка (не bytes).
    # xml_declaration=True — добавить <?xml version="1.0"?>.
    xml_str = ET.tostring(root, encoding="unicode")
    print(f"\n  tostring (без отступов):\n{xml_str}")

    # -------------------------------------------------------------
    # КРАСИВЫЙ ВЫВОД: indent (Python 3.9+)
    # -------------------------------------------------------------
    # По умолчанию XML «в одну строку». Для читаемого вывода —
    # ET.indent(tree, space="  ").
    ET.indent(tree, space="  ")
    print(f"\n  после ET.indent (красиво):\n{ET.tostring(root, encoding='unicode')}")

    # -------------------------------------------------------------
    # ЗАПИСЬ В ФАЙЛ: tree.write
    # -------------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "catalog.xml"
        # tree.write(file, encoding=, xml_declaration=)
        # encoding="utf-8" — нормальная кодировка.
        # xml_declaration=True — добавить <?xml ... encoding="utf-8"?>.
        tree.write(path, encoding="utf-8", xml_declaration=True)
        print(f"\n  записано в {path.name}")

        # -------------------------------------------------------------
        # ЧТЕНИЕ XML: parse / fromstring
        # -------------------------------------------------------------

        # ET.parse(file) — разобрать XML из файла.
        # Возвращает ElementTree.
        tree2 = ET.parse(path)
        # getroot() — получить корневой элемент.
        root2 = tree2.getroot()
        print(f"  parse: корень = {root2.tag}, "
              f"детей = {len(root2)}")

        # ET.fromstring(xml_string) — из строки.
        # Возвращает корневой Element (не Tree!).
        root3 = ET.fromstring("<root><item>x</item></root>")
        print(f"  fromstring: tag={root3.tag}, text={root3.text!r}")

        # -------------------------------------------------------------
        # ОБХОД ДЕРЕВА
        # -------------------------------------------------------------

        # iterate() — итератор по ВСЕМ потомкам (включая вложенных).
        # Без аргумента — все элементы, с тегом — только с этим тегом.
        print("\n  все элементы:")
        for elem in root2.iter():
            print(f"    tag={elem.tag}, text={elem.text!r}, attrib={elem.attrib}")

        # findall(path) — все элементы по XPath-подобному пути.
        # Поддерживает только простое подмножество XPath:
        #   'tag', 'parent/child', '*', './/tag' (все потомки).
        books = root2.findall("book")
        print(f"\n  findall('book'): {len(books)} книг")

        for book in books:
            # find(path) — первый элемент по пути или None.
            title = book.find("title")
            author = book.find("author")
            year = book.find("year")
            print(f"    [{book.get('id')}] {title.text} — "
                  f"{author.text} ({year.text})")

        # findtext(path, default="") — текст первого элемента или default.
        # Удобно, чтобы не писать if elem is not None: elem.text.
        print(f"  findtext('book/title') = {root2.findtext('book/title')!r}")
        print(f"  findtext('nope', '—') = {root2.findtext('nope', '—')!r}")

        # iter(tag) — фильтр по тегу.
        # Классический приём для XPath в ElementTree.
        print("\n  все <title>:")
        for elem in root2.iter("title"):
            print(f"    {elem.text}")

        # -------------------------------------------------------------
        # АТРИБУТЫ
        # -------------------------------------------------------------

        # elem.get(name, default=None) — значение атрибута.
        # elem.attrib — весь словарь атрибутов.
        # elem.set(name, value) — установить/изменить.
        first_book = root2.find("book")
        print(f"\n  атрибуты первой книги: {first_book.attrib}")
        print(f"  get('id') = {first_book.get('id')}")
        print(f"  get('nope', '—') = {first_book.get('nope', '—')}")
        first_book.set("year-added", "2026")
        print(f"  после set: {first_book.attrib}")

        # -------------------------------------------------------------
        # МОДИФИКАЦИЯ
        # -------------------------------------------------------------

        # Изменение текста.
        title_elem = first_book.find("title")
        title_elem.text = "Война и мир (издание 2026)"
        print(f"\n  изменённый title: {title_elem.text}")

        # Удаление элемента: parent.remove(child).
        # ВАЖНО: чтобы удалить узел, нужен РОДИТЕЛЬ.
        last_book = root2.findall("book")[-1]
        root2.remove(last_book)
        print(f"  после remove: книг = {len(root2.findall('book'))}")

        # -------------------------------------------------------------
        # ПРОСТРАНСТВА ИМЁН (namespace)
        # -------------------------------------------------------------
        # В реальных XML часто есть xmlns. ElementTree
        # представляет теги как "{uri}tag".
        ns_xml = '''
        <root xmlns:ns="http://example.com/ns">
            <ns:item>значение</ns:item>
            <item>без namespace</item>
        </root>
        '''
        ns_root = ET.fromstring(ns_xml)
        for child in ns_root:
            print(f"\n  NS: tag={child.tag!r}, text={child.text!r}")

        # Поиск с namespace: используйте тот же формат "{uri}tag".
        ns_uri = "http://example.com/ns"
        found = ns_root.findall(f"{{{ns_uri}}}item")
        print(f"  findall с namespace: {[e.text for e in found]}")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """
    Прогоняет все демонстрации подряд.
    """
    print("=" * 60)
    print("ТЕКСТ, ДАТА И ВРЕМЯ — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    demo_re_basic()
    demo_string()
    demo_datetime()
    demo_time()
    demo_json()
    demo_csv()
    demo_xml()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
