# -*- coding: utf-8 -*-
"""
====================================================================
ИНТРОСПЕКЦИЯ И ОТЛАДКА В PYTHON — ПОДРОБНЫЙ РАЗБОР
====================================================================

12 модулей стандартной библиотеки:

  1.  pprint        — «красивый» вывод структур данных
  2.  inspect       — интроспекция: сигнатуры, исходники, классы
  3.  traceback     — форматирование и разбор исключений
  4.  pdb           — интерактивный отладчик (пошаговое выполнение)
  5.  timeit        — замеры времени маленьких фрагментов кода
  6.  cProfile      — профилирование производительности (C-реализация)
  7.  pstats        — анализ результатов cProfile
  8.  doctest       — тесты прямо в docstring
  9.  warnings      — управление предупреждениями (deprecation и т.п.)
  10. faulthandler  — дамп стека при падении/зависании
  11. trace         — трассировка выполнения (какие строки выполнялись)
  12. sys.settrace  — низкоуровневая трассировка (кратко)

Для каждой функции: ЧТО делает, ЗАЧЕМ нужна, КОГДА применять.

Запуск:
    python introspection_debugging.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------

import tempfile
import pprint
# pprint — pretty print: форматированный вывод структур.
# Удобно для отладки больших dict/list — с отступами, переносами,
# сортировкой ключей.

import inspect
# inspect — интроспекция кода: узнать сигнатуру функции,
# исходный код, классы, методы, модули, стек вызовов.

import traceback
# traceback — работа с traceback (стек вызовов при исключении):
# печать, форматирование, извлечение кадров.

import pdb
# pdb — интерактивный отладчик (Python Debugger).
# Пошаговое выполнение, точки останова, просмотр переменных.

import timeit
# timeit — точный замер времени маленьких фрагментов.
# Запускает код много раз, отбрасывает «прогрев», даёт стабильный
# результат. Идеален для сравнения вариантов реализации.

import cProfile
# cProfile — профилировщик (C-реализация, быстрый).
# Показывает, какие функции сколько времени заняли,
# сколько раз вызваны.

import pstats
# pstats — анализ результатов cProfile: сортировка, фильтрация,
# вывод в удобном виде.

import doctest
# doctest — тесты в docstring'ах.
# Извлекает примеры из >>> и проверяет, что вывод совпадает.

import warnings
# warnings — управление предупреждениями.
# Не ошибки — но важно: deprecation, потенциальные проблемы.

import faulthandler
# faulthandler — дамп стека при падении (segfault) или по сигналу.
# Помогает при отладке «зависаний» и падений в C-расширениях.

import trace
# trace — трассировка выполнения: какие строки выполнялись,
# какие функции вызывались.

import sys
# sys — для sys.settrace, sys.getrefcount, sys.exc_info.

import io
# io — для перехвата вывода в StringIO.

import logging
# logging — для демонстрации warnings vs logging.


# =====================================================================
# РАЗДЕЛ 1. PPTINT — КРАСИВЫЙ ВЫВОД
# =====================================================================

def demo_pprint() -> None:
    """
    pprint — pretty print: форматированный вывод структур.

    ЗАЧЕМ:
      - print(big_dict) выдаёт одну длинную строку — неудобно.
      - pprint разбивает по строкам, добавляет отступы,
        сортирует ключи (опционально).
      - Для отладки больших вложенных структур — незаменимо.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Отладка сложных данных (API-ответы, конфиги, деревья).
      - Логи с человекочитаемыми структурами.
      - Печать результатов запросов/парсинга.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Для сериализации (это не JSON — только представление).
      - Для машинного парсинга (repr не гарантирует валидный синтаксис).
    """
    print("\n" + "=" * 60)
    print("1. PPTINT")
    print("=" * 60)

    # Сложная вложенная структура.
    data = {
        "users": [
            {"id": 1, "name": "Иван", "tags": ["python", "sql"], "active": True},
            {"id": 2, "name": "Мария", "tags": ["tkinter"], "active": False},
            {"id": 3, "name": "Пётр", "tags": ["python", "sql", "linux"], "active": True},
        ],
        "meta": {
            "version": 1,
            "author": "admin",
            "created": "2026-12-15",
            "nested": {"deep": {"deeper": [1, 2, 3, {"key": "value"}]}},
        },
        "numbers": list(range(20)),
    }

    # -------------------------------------------------------------
    # ОБЫЧНЫЙ print vs pprint
    # -------------------------------------------------------------
    print("\n  print(data) — одна длинная строка:")
    print("   ", repr(data)[:100], "...")

    print("\n  pprint.pprint(data):")
    pprint.pprint(data)

    # -------------------------------------------------------------
    # ОСНОВНЫЕ ПАРАМЕТРЫ
    # -------------------------------------------------------------
    # pprint.pprint(obj, indent=1, width=80, depth=None, compact=False,
    #               sort_dicts=True, stream=sys.stdout)
    #
    # indent      — отступ на уровень (по умолчанию 1).
    # width       — максимальная ширина строки (по умолчанию 80).
    # depth       — глубина вложенности (None = без ограничения).
    # compact     — компактнее упаковывать (True — экономит место).
    # sort_dicts  — сортировать ключи dict (по умолчанию True).
    # stream      — куда печатать (по умолчанию sys.stdout).

    print("\n  pprint(..., indent=4, width=60):")
    pprint.pprint(data, indent=4, width=60)

    print("\n  pprint(..., depth=2) — только 2 уровня:")
    pprint.pprint(data, depth=2)

    print("\n  pprint(..., sort_dicts=False) — порядок вставки:")
    pprint.pprint({"z": 1, "a": 2, "m": 3}, sort_dicts=False)

    # -------------------------------------------------------------
    # pformat — вернуть строку вместо печати
    # -------------------------------------------------------------
    # pprint.pformat(obj, ...) — то же, но возвращает строку.
    # Удобно для логов, записи в файл.
    text = pprint.pformat(data, indent=2)
    print(f"\n  pformat: {len(text)} символов")
    print(f"  первые строки:\n{text[:200]}...")

    # -------------------------------------------------------------
    # isreadable / isrecursive
    # -------------------------------------------------------------
    # pprint.isreadable(obj) — можно ли безопасно eval() обратно?
    # (не всё, что печатает pprint, можно вычислить).
    # pprint.isrecursive(obj) — есть ли циклы (self-reference)?
    print(f"\n  isreadable(data) = {pprint.isreadable(data)}")
    print(f"  isreadable('hi') = {pprint.isreadable('hi')}")

    # Рекурсивная структура — pprint справится (покажет <Recursion>).
    recursive = {"a": 1}
    recursive["self"] = recursive   # цикл!
    print("\n  рекурсивная структура:")
    pprint.pprint(recursive)

    # -------------------------------------------------------------
    # PrettyPrinter — настроить один раз
    # -------------------------------------------------------------
    # Если параметры одинаковые — создайте свой объект.
    pp = pprint.PrettyPrinter(indent=2, width=60, sort_dicts=False)
    print("\n  PrettyPrinter:")
    pp.pprint({"name": "Иван", "age": 30, "tags": ["python"]})

    # Методы:
    #   pp.pprint(obj)  — напечатать.
    #   pp.pformat(obj) — вернуть строку.
    #   pp.isreadable(obj) / pp.isrecursive(obj).


# =====================================================================
# РАЗДЕЛ 2. INSPECT — ИНТРОСПЕКЦИЯ КОДА
# =====================================================================

def _helper_for_inspect(a: int, b: str = "hello", *args, **kwargs) -> str:
    """Пример функции для интроспекции.

    Args:
        a: первое число.
        b: строка (по умолчанию 'hello').

    Returns:
        Строка-описание.
    """
    return f"a={a}, b={b}, args={args}, kwargs={kwargs}"


class _SampleClass:
    """Класс для демонстрации inspect."""

    class_attr = "class value"

    def __init__(self, x: int) -> None:
        self.x = x

    def method(self, y: int) -> int:
        """Метод класса."""
        return self.x + y

    @staticmethod
    def static_method() -> str:
        """Статический метод."""
        return "static"

    @classmethod
    def class_method(cls) -> str:
        """Классовый метод."""
        return f"class method of {cls.__name__}"


def demo_inspect() -> None:
    """
    inspect — интроспекция: узнать о функции/классе/объекте
    всё, что можно узнать изнутри Python.

    ЗАЧЕМ:
      - Написать декоратор, который корректно работает с сигнатурой.
      - Документация/отладка: что за функция, какие параметры.
      - Фреймворки: DI, валидаторы, автодокументация.
      - Инструменты: линтеры, форматтеры, IDE.
      - Разобраться в чужом коде (посмотреть исходник).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Декораторы (нужно знать сигнатуру).
      - Отладка/логирование (кто меня вызвал?).
      - Динамический анализ.
      - Метапрограммирование.
    """
    print("\n" + "=" * 60)
    print("2. INSPECT")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОВЕРКИ ТИПОВ
    # -------------------------------------------------------------
    # inspect.isfunction(obj) — это функция?
    # inspect.ismethod(obj)   — это bound-метод?
    # inspect.isclass(obj)    — это класс?
    # inspect.ismodule(obj)   — это модуль?
    # inspect.isbuiltin(obj)  — встроенная функция (len, print)?
    print("  Проверки типов:")
    print(f"    isfunction(_helper_for_inspect)  = {inspect.isfunction(_helper_for_inspect)}")
    print(f"    isclass(_SampleClass)            = {inspect.isclass(_SampleClass)}")
    print(f"    ismodule(inspect)                = {inspect.ismodule(inspect)}")
    print(f"    isbuiltin(len)                   = {inspect.isbuiltin(len)}")

    obj = _SampleClass(10)
    print(f"    ismethod(obj.method)             = {inspect.ismethod(obj.method)}")

    # -------------------------------------------------------------
    # СИГНАТУРА ФУНКЦИИ: signature()
    # -------------------------------------------------------------
    # inspect.signature(func) — объект Signature.
    # Содержит параметры с типами, значениями по умолчанию,
    # kind (POSITIONAL_ONLY, KEYWORD_ONLY, VAR_POSITIONAL и т.д.).
    sig = inspect.signature(_helper_for_inspect)
    print(f"\n  signature(_helper_for_inspect):")
    print(f"    {sig}")

    # Разбор по параметрам:
    print("\n  параметры:")
    for name, param in sig.parameters.items():
        print(f"    {name:10} kind={param.kind.name:20} "
              f"default={param.default!r:10} annotation={param.annotation}")

    # Тип возврата:
    print(f"\n  return_annotation = {sig.return_annotation}")

    # -------------------------------------------------------------
    # АННОТАЦИИ И ДОКСТРИНГ
    # -------------------------------------------------------------
    # __annotations__ — словарь аннотаций типов.
    # __doc__ — docstring.
    # __name__ — имя функции.
    print(f"\n  __name__ = {_helper_for_inspect.__name__!r}")
    print(f"  __doc__  = {_helper_for_inspect.__doc__!r}")
    print(f"  __annotations__ = {_helper_for_inspect.__annotations__}")

    # -------------------------------------------------------------
    # ИСХОДНЫЙ КОД: getsource / getsourcelines
    # -------------------------------------------------------------
    # inspect.getsource(obj) — исходный код функции/класса/метода.
    # inspect.getsourcelines(obj) — (список строк, номер первой строки).
    # inspect.getfile(obj) — путь к файлу, где определён.
    # Работает, только если исходник доступен (не для built-in).
    print(f"\n  getsource(_helper_for_inspect) — первые 200 символов:")
    source = inspect.getsource(_helper_for_inspect)
    print(f"    {source[:200]!r}...")

    print(f"  getfile: {inspect.getfile(_helper_for_inspect)}")

    # -------------------------------------------------------------
    # ЧЛЕНЫ КЛАССА/МОДУЛЯ: getmembers
    # -------------------------------------------------------------
    # inspect.getmembers(obj, predicate=None) — список пар (имя, значение).
    # predicate — фильтр (например, inspect.isfunction).
    # Часто используется: «какие методы есть у класса?»
    print("\n  Методы _SampleClass (только функции):")
    for name, member in inspect.getmembers(_SampleClass, inspect.isfunction):
        print(f"    {name}: {member}")

    # Публичные (без _):
    print("\n  Публичные атрибуты/методы:")
    for name, member in inspect.getmembers(_SampleClass):
        if not name.startswith("_"):
            print(f"    {name} = {member!r}")

    # -------------------------------------------------------------
    # СТЕК ВЫЗОВОВ: stack / currentframe
    # -------------------------------------------------------------
    # inspect.stack() — список FrameInfo текущего стека вызовов.
    # Полезно: «кто меня вызвал?» для логирования, декораторов.
    # inspect.currentframe() — текущий кадр (быстрее, но нужно
    # аккуратно освобождать ссылки — иначе утечка).
    def inner() -> str:
        """Кто меня вызвал?"""
        frames = inspect.stack()
        # frames[0] — сам inner.
        # frames[1] — функция, которая вызвала inner.
        caller = frames[1]
        return f"меня вызвал {caller.function} в {caller.filename}:{caller.lineno}"

    def outer() -> str:
        return inner()

    print(f"\n  stack: {outer()}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ДЕКОРАТОР, СОХРАНЯЮЩИЙ СИГНАТУРУ
    # -------------------------------------------------------------
    # Классическая задача: декоратор, который принимает *args/**kwargs.
    # Как узнать, какие аргументы передал пользователь?
    # inspect.signature + sig.bind(*args, **kwargs).
    from functools import wraps

    def log_calls(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            sig = inspect.signature(func)
            # bind — привязать аргументы к параметрам.
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()   # подставить значения по умолчанию
            print(f"    [LOG] вызов {func.__name__}({dict(bound.arguments)})")
            return func(*args, **kwargs)
        return wrapper

    @log_calls
    def greet(name: str, greeting: str = "Hello") -> str:
        return f"{greeting}, {name}!"

    print("\n  декоратор с inspect.signature:")
    result = greet("Иван")
    print(f"    результат: {result!r}")
    result = greet("Мария", greeting="Привет")
    print(f"    результат: {result!r}")


# =====================================================================
# РАЗДЕЛ 3. TRACEBACK — ФОРМАТИРОВАНИЕ ИСКЛЮЧЕНИЙ
# =====================================================================

def demo_traceback() -> None:
    """
    traceback — работа со стеком вызовов при исключении.

    ЗАЧЕМ:
      - Показать пользователю «понятную» ошибку (не просто
        «что-то упало»).
      - Залогировать исключение целиком (с трейсбеком).
      - Разобрать трейсбек программно (извлечь кадры, файлы, строки).
      - Форматировать для разных целей (лог, консоль, email).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - В обработчиках except — для логирования.
      - В CLI — для показа ошибок пользователю.
      - В отладке — для понимания, откуда пришла ошибка.
    """
    print("\n" + "=" * 60)
    print("3. TRACEBACK")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОСТОЙ СПОСОБ: print_exc
    # -------------------------------------------------------------
    # traceback.print_exc() — напечатать текущее исключение.
    # Работает ТОЛЬКО внутри except! Использует sys.exc_info().
    def nested_3():
        return 1 / 0   # ZeroDivisionError

    def nested_2():
        return nested_3()

    def nested_1():
        return nested_2()

    print("\n  traceback.print_exc() внутри except:")
    try:
        nested_1()
    except ZeroDivisionError:
        traceback.print_exc()

    # -------------------------------------------------------------
    # ПОЛУЧИТЬ СТРОКУ: format_exc
    # -------------------------------------------------------------
    # traceback.format_exc() — вернуть строку с трейсбеком.
    # Удобно для логирования.
    try:
        nested_1()
    except ZeroDivisionError:
        tb_string = traceback.format_exc()
        print(f"\n  format_exc: {len(tb_string)} символов")
        print(f"  первые строки:\n{tb_string[:300]}")

    # -------------------------------------------------------------
    # ФОРМАТИРОВАТЬ ИСКЛЮЧЕНИЕ: format_exception
    # -------------------------------------------------------------
    # traceback.format_exception(exc_type, exc_value, exc_tb) —
    # список строк трейсбека.
    # Обычно вызывается через sys.exc_info() внутри except.
    try:
        nested_1()
    except ZeroDivisionError:
        exc_type, exc_value, exc_tb = sys.exc_info()
        lines = traceback.format_exception(exc_type, exc_value, exc_tb)
        print(f"\n  format_exception: {len(lines)} строк")
        print(f"  первая: {lines[0]!r}")
        print(f"  последняя: {lines[-1]!r}")

    # -------------------------------------------------------------
    # РАЗОБРАТЬ ТРЕЙСБЕК: extract_tb / walk_tb
    # -------------------------------------------------------------
    # traceback.extract_tb(exc_tb) — список FrameSummary.
    # Каждый FrameSummary: filename, lineno, name, line.
    # Полезно: «на какой строке упало? в какой функции?».
    try:
        nested_1()
    except ZeroDivisionError:
        exc_type, exc_value, exc_tb = sys.exc_info()

        print("\n  extract_tb:")
        frames = traceback.extract_tb(exc_tb)
        for frame in frames:
            print(f"    {frame.filename}:{frame.lineno} в {frame.name}()")
            print(f"      {frame.line}")

        # walk_tb — итератор по кадрам (лениво).
        print("\n  walk_tb (то же, лениво):")
        for frame in traceback.walk_tb(exc_tb):
            # frame — кортеж (frame_object, lineno).
            print(f"    lineno={frame[1]}")

    # -------------------------------------------------------------
    # РУЧНАЯ ФОРМАТИРОВКА
    # -------------------------------------------------------------
    # Иногда нужно свой формат (например, только имя функции и строка).
    try:
        nested_1()
    except ZeroDivisionError:
        exc_type, exc_value, exc_tb = sys.exc_info()
        frames = traceback.extract_tb(exc_tb)

        print("\n  кастомный формат (только последние 3 кадра):")
        for frame in frames[-3:]:
            print(f"    {frame.name}() — {frame.filename.split('/')[-1]}:{frame.lineno}")

    # -------------------------------------------------------------
    # print_stack / format_stack — БЕЗ исключения
    # -------------------------------------------------------------
    # traceback.print_stack() — напечатать ТЕКУЩИЙ стек.
    # Полезно для отладки: «как мы сюда попали?».
    # format_stack() — вернуть строку.
    def trace_me():
        print("\n  traceback.print_stack() — текущий стек:")
        # Ограничим вывод — только последние 3 кадра.
        traceback.print_stack(limit=3)

    trace_me()

    # -------------------------------------------------------------
    # ЛОГИРОВАНИЕ ИСКЛЮЧЕНИЙ
    # -------------------------------------------------------------
    # Классический приём: logging.exception() внутри except
    # автоматически добавляет трейсбек.
    logger = logging.getLogger("traceback_demo")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
    logger.addHandler(handler)

    try:
        nested_1()
    except ZeroDivisionError:
        logger.exception("что-то пошло не так")

    log_output = stream.getvalue()
    print(f"\n  logging.exception:")
    print(f"    первые 200 символов: {log_output[:200]!r}...")

    # -------------------------------------------------------------
    # ВАЖНО
    # -------------------------------------------------------------
    print("\n  Правила:")
    print("  1. НЕ глотайте исключения: except: pass — ПЛОХО.")
    print("  2. Логируйте трейсбек: logger.exception() / traceback.format_exc().")
    print("  3. Для пользователя — короткое сообщение, для лога — полный трейсбек.")
    print("  4. Не теряйте исходное исключение: raise ... from exc.")


# =====================================================================
# РАЗДЕЛ 4. PDB — ИНТЕРАКТИВНЫЙ ОТЛАДЧИК
# =====================================================================

def demo_pdb() -> None:
    """
    pdb — интерактивный отладчик (Python Debugger).

    ЗАЧЕМ:
      - Пошагово выполнить код и посмотреть переменные.
      - Понять, почему код ведёт себя не так.
      - Поставить точку останова и остановиться в нужном месте.
      - Исследовать состояние программы «в моменте».

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Отладка сложных случаев (print не помогает).
      - Исследование чужого кода.
      - Понимание потоков выполнения.

    ⚠️ ВАЖНО:
      - pdb.set_trace() БЛОКИРУЕТ выполнение — откроется интерактивная
        сессия. В демо-скрипте мы НЕ будем её запускать!
      - Показываем синтаксис и команды.

    АЛЬТЕРНАТИВЫ:
      - IDE (PyCharm, VS Code) — графический отладчик.
      - breakpoint() (Python 3.7+) — встроенная функция,
        вызывает pdb (или другой отладчик через PYTHONBREAKPOINT).
      - ipdb, pudb — улучшенные версии.
    """
    print("\n" + "=" * 60)
    print("4. PDB — ИНТЕРАКТИВНЫЙ ОТЛАДЧИК")
    print("=" * 60)

    # -------------------------------------------------------------
    # ТОЧКА ОСТАНОВА
    # -------------------------------------------------------------
    # Два способа:
    #   1) import pdb; pdb.set_trace() — открыть pdb.
    #   2) breakpoint() — встроенная (Python 3.7+), вызывает pdb
    #      (или другой отладчик через PYTHONBREAKPOINT).
    #
    # В демо — НЕ вызываем, чтобы не блокировать.

    def buggy_function(x: int) -> int:
        """Функция с «багом» — для демонстрации."""
        # В реальной жизни здесь была бы:
        #   breakpoint()
        # или
        #   import pdb; pdb.set_trace()
        result = x * 2
        return result + 1

    print("  В демо НЕ вызываем pdb.set_trace()/breakpoint(),")
    print("  чтобы не блокировать выполнение.")
    print(f"  buggy_function(5) = {buggy_function(5)}")

    # -------------------------------------------------------------
    # КОМАНДЫ PDB (основные)
    # -------------------------------------------------------------
    print("""
  ОСНОВНЫЕ КОМАНДЫ PDB (после попадания в точку останова):

  Выполнение:
    n  (next)     — выполнить строку, НЕ заходя в функции.
    s  (step)     — выполнить строку, ЗАХОДЯ в функции.
    r  (return)   — выполнить до return из текущей функции.
    c  (continue) — продолжить до следующей точки останова.
    q  (quit)     — выйти из отладчика.

  Просмотр:
    p expr        — вычислить и напечатать выражение.
    pp expr       — pprint (красивый вывод).
    l  (list)     — показать исходник вокруг текущей строки.
    w  (where)    — показать стек вызовов (где мы).
    up / down     — перейти по стеку вверх/вниз.

  Точки останова:
    b line        — поставить breakpoint на строке.
    b file:line   — на строке в файле.
    b func        — в начале функции.
    tbreak line   — временный breakpoint (один раз).
    cl line       — удалить breakpoint.
    cl            — удалить все breakpoints.

  Переменные/выражения:
    !stmt         — выполнить Python-код (statement).
    interact      — интерактивная сессия (можно вводить код).
    d             — показать все breakpoints.

  Пост-мортем (после падения):
    pdb.pm()      — открыть отладчик на месте последнего исключения
                    (без breakpoint!).
    pdb.post_mortem(tb) — то же с явным трейсбеком.

  Отладка кода из командной строки:
    python -m pdb script.py    — запустить скрипт под отладчиком
                                  (останавливается на первой строке).
    python -m pdb -c continue script.py — с командой continue.
""")

    # -------------------------------------------------------------
    # ПРОГРАММНЫЙ ЗАПУСК PDB (без интерактива)
    # -------------------------------------------------------------
    # pdb.Pdb() — объект отладчика.
    # .run(cmd, globals, locals) — выполнить команду под отладкой.
    # .runeval(expr) — вычислить выражение.
    #
    # В демо покажем только, что объект создаётся.
    debugger = pdb.Pdb()
    print(f"  pdb.Pdb() создан: {debugger!r}")

    # -------------------------------------------------------------
    # ПОСТ-МОРТЕМ ОТЛАДКА
    # -------------------------------------------------------------
    # Классический приём: если программа упала — открыть pdb
    # на месте падения, чтобы исследовать состояние.
    #
    #   try:
    #       do_something()
    #   except:
    #       import pdb; pdb.post_mortem()
    #
    # В демо — НЕ запускаем.
    print("\n  pdb.post_mortem() — открыть отладчик на месте исключения.")
    print("  Полезно, когда программа упала и надо понять, что случилось.")

    # -------------------------------------------------------------
    # breakpoint() — встроенный хук
    # -------------------------------------------------------------
    # breakpoint() — встроенная функция с Python 3.7.
    # По умолчанию вызывает pdb.set_trace().
    # Можно переопределить через переменную окружения PYTHONBREAKPOINT:
    #   PYTHONBREAKPOINT=ipdb.set_trace python script.py
    #   PYTHONBREAKPOINT=0 python script.py  — отключить breakpoint().
    print("\n  breakpoint() — встроенный вызов отладчика (3.7+).")
    print("  PYTHONBREAKPOINT=ipdb.set_trace — использовать ipdb.")

    # -------------------------------------------------------------
    # ВАЖНО
    # -------------------------------------------------------------
    print("\n  Правила:")
    print("  1. НЕ оставляйте breakpoint()/pdb.set_trace() в коде!")
    print("     (или используйте условный дебаг: if DEBUG: breakpoint()).")
    print("  2. Для сложных случаев — IDE-отладчик удобнее.")
    print("  3. pdb.post_mortem() — быстрый способ исследовать падение.")


# =====================================================================
# РАЗДЕЛ 5. TIMEIT — ЗАМЕРЫ ВРЕМЕНИ
# =====================================================================

def demo_timeit() -> None:
    """
    timeit — точный замер времени маленьких фрагментов кода.

    ЗАЧЕМ:
      - Сравнить производительность вариантов (list vs generator,
        f-строка vs %, append vs +, и т.п.).
      - Микро-бенчмарки для оптимизации.
      - Проверить «гипотезу о быстродействии».

    КАК РАБОТАЕТ:
      - Запускает код N раз (number) в цикле.
      - Повторяет R раз (repeat), берёт лучшее.
      - Отбрасывает «прогрев» и шум.
      - Даёт стабильные, воспроизводимые результаты.

    ВАЖНО:
      - Для маленьких фрагментов (микросекунды–миллисекунды).
      - Для больших фрагментов — обычный time.perf_counter
        или cProfile (см. следующий раздел).
      - Не заменяет профайлер — показывает только «этот кусок».
    """
    print("\n" + "=" * 60)
    print("5. TIMEIT")
    print("=" * 60)

    # -------------------------------------------------------------
    # БАЗОВОЕ ИСПОЛЬЗОВАНИЕ
    # -------------------------------------------------------------
    # timeit.timeit(stmt='pass', setup='pass', number=1000000,
    #               globals=None)
    #
    # stmt    — код, который замеряем (строка или callable).
    # setup   — код подготовки (импорты, переменные).
    # number  — сколько раз запустить (по умолчанию 1_000_000).
    # globals — пространство имён (если stmt ссылается на переменные).
    #
    # Возвращает: ВРЕМЯ ВЫПОЛНЕНИЯ (в секундах).

    # Пример: скорость создания списка через append vs comprehension.
    t1 = timeit.timeit(
        "for i in range(100): result.append(i)",
        setup="result = []",
        number=100_000,
    )
    print(f"  append в цикле (100 итераций × 100k):  {t1:.4f} сек")

    t2 = timeit.timeit(
        "[i for i in range(100)]",
        number=100_000,
    )
    print(f"  list comprehension (100 итераций × 100k): {t2:.4f} сек")
    print(f"  comprehension быстрее в ~{t1 / t2:.2f}x раз")

    # -------------------------------------------------------------
    # СРАВНЕНИЕ ВАРИАНТОВ
    # -------------------------------------------------------------
    print("\n  Сравнение способов склеить строки:")

    # f-строка.
    t_fstring = timeit.timeit(
        'f"a={a}, b={b}"',
        setup="a, b = 1, 2",
        number=100_000,
    )

    # %-форматирование.
    t_percent = timeit.timeit(
        '"a=%d, b=%d" % (a, b)',
        setup="a, b = 1, 2",
        number=100_000,
    )

    # .format().
    t_format = timeit.timeit(
        '"a={}, b={}".format(a, b)',
        setup="a, b = 1, 2",
        number=100_000,
    )

    print(f"    f-строка:  {t_fstring:.6f} сек")
    print(f"    %-стиль:   {t_percent:.6f} сек")
    print(f"    .format(): {t_format:.6f} сек")
    print(f"    самый быстрый: {'f-строка' if t_fstring == min(t_fstring, t_percent, t_format) else '%-стиль' if t_percent == min(t_fstring, t_percent, t_format) else '.format()'}")

    # -------------------------------------------------------------
    # REPEAT — БОЛЕЕ СТАБИЛЬНЫЙ РЕЗУЛЬТАТ
    # -------------------------------------------------------------
    # timeit.repeat(stmt, setup, repeat=5, number=100000) —
    # повторяет замер несколько раз.
    # Возвращает список результатов (по одному на repeat).
    # Берут МИНИМУМ (лучший результат) — он самый чистый
    # (меньше влияния шума и GC).
    results = timeit.repeat(
        "[i for i in range(100)]",
        repeat=5,
        number=10_000,
    )
    print(f"\n  repeat (5 раз): {[f'{r:.6f}' for r in results]}")
    print(f"  минимальное:    {min(results):.6f} сек")
    print(f"  медиана:        {sorted(results)[2]:.6f} сек")

    # -------------------------------------------------------------
    # CALLABLE — передать функцию напрямую
    # -------------------------------------------------------------
    # stmt может быть функцией (callable) — удобнее, чем строка.
    def method_a(n: int) -> int:
        return sum(i for i in range(n))

    def method_b(n: int) -> int:
        return n * (n - 1) // 2   # математическая формула (быстрее!)

    # Нужно обернуть в lambda, потому что timeit вызывает без аргументов.
    t_a = timeit.timeit(lambda: method_a(100), number=10_000)
    t_b = timeit.timeit(lambda: method_b(100), number=10_000)
    print(f"\n  метод A (sum):  {t_a:.4f} сек")
    print(f"  метод B (форм): {t_b:.4f} сек")
    print(f"  B быстрее в ~{t_a / t_b:.1f}x раз")

    # -------------------------------------------------------------
    # Timer — переиспользуемый объект
    # -------------------------------------------------------------
    # timeit.Timer(stmt, setup) — объект для многократных замеров.
    # .timeit(number) — один замер.
    # .repeat(repeat, number) — несколько замеров.
    # .autorange() — сам подбирает number (чтобы замер длился ~0.2 с).
    timer = timeit.Timer("[i for i in range(100)]")
    # autorange — удобно: не надо угадывать number.
    number, time_taken = timer.autorange()
    print(f"\n  autorange: number={number}, время={time_taken:.4f} сек")

    # -------------------------------------------------------------
    # ИЗ КОМАНДНОЙ СТРОКИ
    # -------------------------------------------------------------
    # python -m timeit "[i for i in range(100)]"
    # python -m timeit -s "a=1" "a+1"
    # -s — setup, -n — number, -r — repeat.
    print("\n  Из командной строки:")
    print("    python -m timeit '[i for i in range(100)]'")
    print("    python -m timeit -s 'a=1' 'a+1'")

    # -------------------------------------------------------------
    # ВАЖНО
    # -------------------------------------------------------------
    print("\n  Правила:")
    print("  1. Замеряйте ТОЛЬКО маленькие фрагменты (не секунды!).")
    print("  2. Используйте repeat + min (лучший результат).")
    print("  3. Не полагайтесь на «абсолютные» секунды — они зависят")
    print("     от машины. Сравнивайте варианты.")
    print("  4. Для реальных «горячих точек» — cProfile (см. ниже).")
    print("  5. Не оптимизируйте преждевременно — только после замера!")


# =====================================================================
# РАЗДЕЛ 6. CPROFILE — ПРОФИЛИРОВАНИЕ ПРОИЗВОДИТЕЛЬНОСТИ
# =====================================================================

def _profile_helper_a(n: int) -> int:
    """Функция, которая много раз вызывается в демо."""
    total = 0
    for i in range(n):
        total += i * i
    return total


def _profile_helper_b(n: int) -> int:
    """Быстрая альтернатива (формула)."""
    return n * (n - 1) * (2 * n - 1) // 6


def _profile_main() -> int:
    """Функция, которую будем профилировать."""
    # Много вызовов «медленной» helper_a.
    total = 0
    for i in range(100):
        total += _profile_helper_a(100)
    # Несколько вызовов «быстрой» helper_b.
    for i in range(5):
        total += _profile_helper_b(100)
    return total


def demo_cprofile() -> None:
    """
    cProfile — профилировщик производительности (C-реализация).

    ЗАЧЕМ:
      - Понять, какие функции занимают больше всего времени.
      - Найти «горячие точки» (hotspots) — куда уходит CPU.
      - Сколько раз вызывается каждая функция.
      - Оптимизировать то, что действительно важно.

    ЧЕМ ОТЛИЧАЕТСЯ ОТ timeit:
      - timeit: замер ОДНОГО фрагмента кода.
      - cProfile: профиль ВСЕГО выполнения — все функции,
        время, количество вызовов.

    КАК РАБОТАЕТ:
      - Хукает каждый вызов функции (call/return).
      - Считает время (tottime — своё, cumtime — включая потомков).
      - Записывает в файл (или объект pstats.Stats).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Программа «тормозит» — найти виновника.
      - Оптимизация — что оптимизировать в первую очередь.
      - Понимание реального профиля работы.

    ВАЖНО:
      - cProfile добавляет overhead (2-3x замедление).
      - Результаты относительные — сравнивать на одном и том же коде.
    """
    print("\n" + "=" * 60)
    print("6. CPROFILE")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОГРАММНЫЙ ЗАПУСК
    # -------------------------------------------------------------
    # cProfile.Profile() — объект профилировщика.
    # .enable() / .disable() — ручное включение/выключение.
    # .runcall(func, *args) — запустить функцию под профилем.
    # .run(code) — запустить код (compile).
    # .runctx(code, globals, locals) — с явными пространствами имён.
    # .dump_stats(filename) — сохранить в файл (для pstats).

    profiler = cProfile.Profile()

    # Замеряем _profile_main().
    result = profiler.runcall(_profile_main)
    print(f"  _profile_main() = {result}")

    # -------------------------------------------------------------
    # АНАЛИЗ РЕЗУЛЬТАТОВ: pstats (см. следующий раздел)
    # -------------------------------------------------------------
    # Профилировщик сам по себе не показывает результаты —
    # для этого pstats.Stats (см. раздел 7).
    # Здесь — базовый вывод через pstats, чтобы понять.
    import pstats

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.sort_stats("cumtime")   # сортировка по cumtime (см. ниже)
    stats.print_stats(10)         # первые 10 строк

    print("\n  --- Статистика (отсортировано по cumtime, топ-10) ---")
    print(stream.getvalue())

    # -------------------------------------------------------------
    # СОХРАНЕНИЕ В ФАЙЛ
    # -------------------------------------------------------------
    # profiler.dump_stats(filename) — сохранить «сырые» данные.
    # Потом можно открыть через pstats.Stats(filename) и
    # анализировать (в другой программе/скрипте).
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmp:
        stats_file = Path(tmp) / "profile.stats"
        profiler.dump_stats(str(stats_file))
        print(f"  статистика сохранена в {stats_file.name}")
        print(f"  размер: {stats_file.stat().st_size} байт")
        print(f"  читать: pstats.Stats('{stats_file}')")

    # -------------------------------------------------------------
    # ИЗ КОМАНДНОЙ СТРОКИ
    # -------------------------------------------------------------
    # python -m cProfile script.py — запустить скрипт под профайлером.
    # python -m cProfile -s cumtime script.py — с сортировкой.
    # python -m cProfile -o profile.stats script.py — сохранить в файл.
    # python -m cProfile -s tottime -m mymodule — для модуля.
    print("\n  Из командной строки:")
    print("    python -m cProfile script.py")
    print("    python -m cProfile -s cumtime script.py")
    print("    python -m cProfile -o profile.stats script.py")

    # -------------------------------------------------------------
    # КЛЮЧЕВЫЕ ПОНЯТИЯ
    # -------------------------------------------------------------
    print("""
  КЛЮЧЕВЫЕ ПОНЯТИЯ В СТАТИСТИКЕ:

  ncalls   — сколько раз вызывалась функция.
  tottime  — ВРЕМЯ В САМОЙ ФУНКЦИИ (без потомков).
  cumtime  — ВРЕМЯ ВКЛЮЧАЯ ПОТОМКОВ (от входа до выхода).
  percall  — среднее на один вызов (tottime/ncalls и cumtime/ncalls).

  ВАЖНО:
    - tottime — «где реально крутится CPU».
    - cumtime — «сколько заняла функция целиком».
    - Функция с большим tottime — оптимизировать её код.
    - Функция с большим cumtime, но малым tottime — оптимизировать
      её потомков (смотреть вглубь).
""")


# =====================================================================
# РАЗДЕЛ 7. PSTATS — АНАЛИЗ ПРОФИЛЯ
# =====================================================================

def demo_pstats() -> None:
    """
    pstats — анализ и форматирование результатов cProfile.

    ЗАЧЕМ:
      - Отсортировать статистику по разным критериям.
      - Отфильтровать только нужное (по имени, по времени).
      - Вывести в удобном виде.
      - Сравнить два профиля.

    ЧТО ВЫВОДИТ:
      Каждая строка: ncalls, tottime, percall, cumtime, percall, filename:lineno(function).
    """
    print("\n" + "=" * 60)
    print("7. PSTATS")
    print("=" * 60)

    # -------------------------------------------------------------
    # СОБИРАЕМ ПРОФИЛЬ
    # -------------------------------------------------------------
    import pstats

    profiler = cProfile.Profile()
    profiler.runcall(_profile_main)

    # -------------------------------------------------------------
    # Stats — объект статистики
    # -------------------------------------------------------------
    # pstats.Stats(profile_or_filename, stream=sys.stdout)
    # .sort_stats(key) — сортировка по критерию.
    # .print_stats(n) — напечатать топ-n строк.
    # .print_callers(func) — кто вызывает функцию.
    # .print_callees(func) — кого вызывает функция.
    # .strip_dirs() — укоротить пути к файлам.
    # .add(filename) — объединить с другим профилем.
    # .total_tt — общее время tottime.

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)

    # Сортировка по tottime — «где CPU крутится».
    stats.sort_stats("tottime")
    stats.print_stats(5)
    print("  --- sorted by tottime ---")
    print(stream.getvalue())

    # -------------------------------------------------------------
    # КЛЮЧИ СОРТИРОВКИ
    # -------------------------------------------------------------
    print("""  Ключи сортировки (pstats):
    cumtime      — общее время (включая потомков) — по убыванию.
    tottime      — своё время функции — по убыванию.
    calls        — количество вызовов.
    ncalls       — то же (алиас).
    filename     — по имени файла.
    name         — по имени функции.
    pcalls       — по числу примитивных вызовов.
    line         — по номеру строки.
    stdname      — стандартное имя.
    time         — по времени.
    """)

    # -------------------------------------------------------------
    # ФИЛЬТРАЦИЯ
    # -------------------------------------------------------------
    stream2 = io.StringIO()
    stats2 = pstats.Stats(profiler, stream=stream2)
    stats2.sort_stats("cumtime")
    # print_stats('regex') — только функции, подходящие под regex.
    stats2.print_stats("_profile_helper_a")
    print("  --- только _profile_helper_a ---")
    print(stream2.getvalue())

    # -------------------------------------------------------------
    # КТО ВЫЗЫВАЕТ / КОГО ВЫЗЫВАЕТ
    # -------------------------------------------------------------
    # .print_callers(func) — все, кто вызывает func.
    # .print_callees(func) — все, кого вызывает func.
    # Полезно для понимания структуры вызовов.

    stream3 = io.StringIO()
    stats3 = pstats.Stats(profiler, stream=stream3)
    stats3.print_callers("_profile_helper_a")
    print("  --- callers of _profile_helper_a ---")
    print(stream3.getvalue())

    # -------------------------------------------------------------
    # СОХРАНЕНИЕ И ЗАГРУЗКА
    # -------------------------------------------------------------
    # .dump_stats(filename) — сохранить.
    # pstats.Stats(filename) — загрузить.
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmp:
        stats_file = Path(tmp) / "profile.stats"
        stats.dump_stats(str(stats_file))

        # Загрузка и анализ.
        loaded = pstats.Stats(str(stats_file), stream=io.StringIO())
        loaded.strip_dirs()   # короче пути к файлам
        loaded.sort_stats("cumtime")
        print(f"  загружено из файла: {stats_file.name}")
        print(f"  total_tt = {loaded.total_tt:.4f} сек")

    # -------------------------------------------------------------
    # ИЗ КОМАНДНОЙ СТРОКИ
    # -------------------------------------------------------------
    # python -m pstats profile.stats
    # → интерактивная сессия pstats:
    #   sort cumtime
    #   stats 10
    #   callers func_name
    #   callees func_name
    print("\n  Из командной строки:")
    print("    python -m pstats profile.stats")
    print("    (откроется интерактивная сессия pstats)")

    # -------------------------------------------------------------
    # СРАВНЕНИЕ ДВУХ ПРОФИЛЕЙ
    # -------------------------------------------------------------
    # .add(filename) — добавить второй профиль.
    # .print_diff() (Python 3.13+) — сравнить два профиля.
    # Классический приём: было/стало, «стало ли быстрее?»
    print("\n  Сравнение профилей: stats.add(other_stats_file)")
    print("  → объединённая статистика. Для diff — своя логика.")


# =====================================================================
# РАЗДЕЛ 8. DOCTEST — ТЕСТЫ В DOCSTRING
# =====================================================================

def demo_doctest() -> None:
    """
    doctest — тесты прямо в docstring'ах.

    ЗАЧЕМ:
      - Примеры в документации = автоматические тесты.
      - Документация всегда актуальна (тесты проверяют).
      - Быстрый способ протестировать маленькие функции.

    КАК РАБОТАЕТ:
      - Извлекает строки, начинающиеся с >>>, из docstring.
      - Выполняет их и сравнивает вывод с ожидаемым
        (следующие строки без >>>).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Небольшие функции с очевидными примерами.
      - Документация с примерами использования.
      - Дополнение к unittest/pytest (не замена!).

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Сложная логика с подготовкой окружения (фикстуры) —
        unittest/pytest.
      - Сравнение сложных структур с плавающей точкой —
        нужны директивы (ELLIPSIS, FLOAT_CMP).

    ВАЖНО:
      - doctest строг к пробелам, кавычкам, порядку.
      - Не использует фикстуры — только простые примеры.
    """
    print("\n" + "=" * 60)
    print("8. DOCTEST")
    print("=" * 60)

    # -------------------------------------------------------------
    # ФУНКЦИЯ С DOCSTRING-ПРИМЕРАМИ
    # -------------------------------------------------------------
    def add(a: int, b: int) -> int:
        """Складывает два числа.

        >>> add(2, 3)
        5
        >>> add(-1, 1)
        0
        >>> add(0, 0)
        0
        """
        return a + b

    def divide(a: int, b: int) -> float:
        """Делит a на b.

        >>> divide(10, 2)
        5.0
        >>> divide(1, 3)
        0.3333333333333333
        """
        return a / b

    # -------------------------------------------------------------
    # ЗАПУСК ТЕСТОВ: testmod
    # -------------------------------------------------------------
    # doctest.testmod(m=None, verbose=False) — запустить doctest
    # для модуля (или для текущего, если m=None).
    # Возвращает TestResults(failed=..., attempted=...).
    #
    # В демо вызываем с verbose=True для подробного вывода.
    # В реальном коде — без verbose (только ошибки).

    print("\n  Запуск doctest для текущего модуля:")
    # ВАЖНО: в реальном скрипте doctest проверяет ВЕСЬ модуль,
    # включая все docstring'и. Здесь показательно.
    # testmod не проверяет «локальные» функции внутри функции —
    # поэтому для демо используем run_docstring_examples.
    import doctest

    # run_docstring_examples(func, globals, verbose=False) —
    # проверить конкретную функцию.
    print("\n  run_docstring_examples(add):")
    doctest.run_docstring_examples(add, {"add": add}, verbose=True)

    # -------------------------------------------------------------
    # РУЧНОЙ ЗАПУСК С ПЕРЕХВАТОМ ВЫВОДА
    # -------------------------------------------------------------
    # testmod выводит в stdout. Перехватим для демо.
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
        results = doctest.testmod(verbose=False)
    finally:
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout

    print(f"  testmod: failed={results.failed}, attempted={results.attempted}")
    if output:
        print(f"  вывод: {output[:200]!r}")

    # -------------------------------------------------------------
    # ДИРЕКТИВЫ DOCTEST
    # -------------------------------------------------------------
    # Иногда точное сравнение не подходит:
    #   - плавающая точка,
    #   - длинные строки,
    #   - недетерминированный вывод (id, время).
    #
    # Директивы:
    #   # doctest: +ELLIPSIS    — «...» в ожидаемом выводе = любой текст.
    #   # doctest: +SKIP        — пропустить пример.
    #   # doctest: +NORMALIZE_WHITESPACE — нормализовать пробелы.
    #   # doctest: +IGNORE_EXCEPTION_DETAIL — не сравнивать детали исключения.
    #   # doctest: +FLOAT_CMP    — сравнить float с точностью (нужен
    #                              pytest-doctestplus).

    def format_data(data: dict) -> str:
        """Форматирует словарь.

        >>> format_data({"a": 1})
        "{'a': 1}"

        >>> format_data({"a": 1, "b": 2})  # doctest: +ELLIPSIS
        "{'a': 1...}"

        >>> result = format_data({"x": 10})  # doctest: +SKIP
        >>> print(result)
        {'x': 10}
        """
        return str(data)

    print("\n  run_docstring_examples(format_data):")
    doctest.run_docstring_examples(format_data, {"format_data": format_data})

    # -------------------------------------------------------------
    # ИЗ КОМАНДНОЙ СТРОКИ
    # -------------------------------------------------------------
    # python -m doctest module.py         — проверить модуль.
    # python -m doctest -v module.py      — с подробным выводом.
    # python -m doctest -v module.py      — только ошибки.
    #
    # В pytest: pytest --doctest-modules — запускает doctest вместе с тестами.
    print("\n  Из командной строки:")
    print("    python -m doctest module.py")
    print("    python -m doctest -v module.py")
    print("    pytest --doctest-modules")

    # -------------------------------------------------------------
    # ВАЖНО
    # -------------------------------------------------------------
    print("\n  Правила:")
    print("  1. doctest — не замена unittest/pytest.")
    print("  2. Пишите ПРОСТЫЕ примеры (без фикстур, без сложной подготовки).")
    print("  3. Используйте директивы для недетерминированного вывода.")
    print("  4. Проверяйте только публичный API.")
    print("  5. Хорошая документация = актуальные примеры = тесты.")


# =====================================================================
# РАЗДЕЛ 9. WARNINGS — ПРЕДУПРЕЖДЕНИЯ
# =====================================================================

def demo_warnings() -> None:
    """
    warnings — управление предупреждениями.

    ЗАЧЕМ:
      - Сообщить о потенциальной проблеме (не ошибке):
        устаревший API, странное поведение, конфликт версий.
      - Пометки для пользователей (deprecation).
      - Включать/выключать/превращать в ошибки по желанию.

    КЛАССЫ ПРЕДУПРЕЖДЕНИЙ (иерархия):
      Warning (базовый)
        ├── UserWarning          — по умолчанию для warn().
        ├── DeprecationWarning   — устаревший API (видим только в __main__).
        ├── FutureWarning        — поведение изменится в будущем.
        ├── RuntimeWarning       — подозрительное поведение в рантайме.
        ├── ResourceWarning      — незакрытые файлы/сокеты (по умолчанию выкл.).
        ├── SyntaxWarning        — подозрительный синтаксис.
        ├── ImportWarning        — проблемы с импортом.
        ├── UnicodeWarning       — проблемы с Unicode.
        └── BytesWarning         — проблемы с bytes.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Ваша библиотека: предупредить о deprecation.
      - Приложение: сообщить о странной конфигурации.
      - НЕ для ошибок (это исключения!).

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Для важных ошибок — raise исключения.
      - Для информационных сообщений — logging.
    """
    print("\n" + "=" * 60)
    print("9. WARNINGS")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОСТОЕ ПРЕДУПРЕЖДЕНИЕ: warnings.warn
    # -------------------------------------------------------------
    # warnings.warn(message, category=UserWarning, stacklevel=1)
    # message  — текст (str) или экземпляр Warning.
    # category — класс предупреждения.
    # stacklevel — на каком уровне стека показать (1 = эта функция,
    #              2 = вызывающий, ...). Для библиотек — 2,
    #              чтобы указывать на пользователя.
    #
    # ВАЖНО: по умолчанию предупреждение выводится ОДИН РАЗ
    # для каждого уникального (message, category, module, lineno).

    print("\n  Базовый warnings.warn:")
    warnings.warn("Это простое предупреждение", UserWarning, stacklevel=2)

    # -------------------------------------------------------------
    # КАТЕГОРИИ
    # -------------------------------------------------------------
    print("\n  Разные категории:")
    warnings.warn("Устаревший API", DeprecationWarning, stacklevel=2)
    warnings.warn("Изменится в будущем", FutureWarning, stacklevel=2)
    warnings.warn("Странное поведение", RuntimeWarning, stacklevel=2)

    # ВАЖНО: DeprecationWarning по умолчанию скрыт (кроме __main__).
    # Чтобы увидеть — нужно явно включить (см. фильтры ниже).

    # -------------------------------------------------------------
    # ФИЛЬТРЫ: warnings.filterwarnings
    # -------------------------------------------------------------
    # filterwarnings(action, message='', category=Warning,
    #                module='', lineno=0, append=False)
    #
    # action:
    #   'default'   — показать первое вхождение (по умолчанию).
    #   'error'     — превратить в исключение (полезно для тестов!).
    #   'ignore'    — не показывать.
    #   'always'    — показывать каждое.
    #   'module'    — показать первое в модуле.
    #   'once'      — показать один раз (глобально).

    print("\n  filterwarnings('always'):")
    # Включаем показ ВСЕХ предупреждений.
    old_filters = warnings.filters.copy()
    warnings.simplefilter("always")
    warnings.warn("видно всегда", UserWarning, stacklevel=2)
    warnings.warn("видно всегда", UserWarning, stacklevel=2)   # второй раз тоже видно!

    print("\n  filterwarnings('error'): превращает в исключение:")
    warnings.simplefilter("error")
    try:
        warnings.warn("стало ошибкой!", UserWarning, stacklevel=2)
    except UserWarning as exc:
        print(f"  поймали как исключение: {exc}")

    # Восстанавливаем фильтры.
    warnings.filters[:] = old_filters

    # -------------------------------------------------------------
    # КОНТЕКСТНЫЙ МЕНЕДЖЕР: catch_warnings
    # -------------------------------------------------------------
    # warnings.catch_warnings(record=True) — контекст, в котором
    # можно перехватить все предупреждения.
    # .simplefilter('always') — включить показ всех.
    # list(w) — список WarningMessage.
    #
    # ИДЕАЛЬНО ДЛЯ ТЕСТОВ: «выдало ли моё предупреждение?»
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        warnings.warn("первое", UserWarning)
        warnings.warn("второе", DeprecationWarning)

        print(f"\n  catch_warnings: поймано {len(caught)} предупреждений")
        for w in caught:
            print(f"    {w.category.__name__}: {w.message}")

    # -------------------------------------------------------------
    # DEPRECATION: рекомендованный паттерн
    # -------------------------------------------------------------
    # Классический паттерн для библиотек:
    # - пометить устаревшую функцию,
    # - использовать warnings.warn с DeprecationWarning и stacklevel=2.
    def old_api(x: int) -> int:
        """Устаревшая функция."""
        warnings.warn(
            "old_api устарела и будет удалена в версии 2.0. "
            "Используйте new_api.",
            DeprecationWarning,
            stacklevel=2,
        )
        return x * 2

    def new_api(x: int) -> int:
        """Новая функция."""
        return x * 2

    print("\n  Паттерн deprecation (с показом):")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        old_api(5)
        print(f"  предупреждений: {len(caught)}")
        for w in caught:
            print(f"    {w.category.__name__}: {w.message}")

    # -------------------------------------------------------------
    # ВАЖНО: warnings vs logging
    # -------------------------------------------------------------
    print("""
  warnings vs logging:

    warnings:
      - для разработчиков (deprecation, странное поведение);
      - Python сам управляет фильтрами;
      - по умолчанию показывается один раз для каждого уникального.

    logging:
      - для операторов/администраторов (события в рантайме);
      - вы сами настраиваете уровни (DEBUG/INFO/WARNING/ERROR);
      - в файлы, консоль, syslog.

  Правило:
    - Если пользователь может что-то сделать — logging.
    - Если это «странность» кода — warnings.
    - Если ошибка — raise.
""")

    # -------------------------------------------------------------
    # ИЗ КОМАНДНОЙ СТРОГИ И ПЕРЕМЕННЫХ ОКРУЖЕНИЯ
    # -------------------------------------------------------------
    # python -W default script.py    — показать все warnings.
    # python -W error script.py      — превратить в ошибки.
    # python -W ignore script.py     — скрыть warnings.
    # PYTHONWARNINGS=default python script.py — то же через env.
    print("  Из командной строки:")
    print("    python -W default script.py")
    print("    python -W error script.py    (все warnings → исключения)")
    print("    python -W ignore script.py")
    print("    PYTHONWARNINGS=default python script.py")


# =====================================================================
# РАЗДЕЛ 10. FAULTHANDLER — ДАМП ПРИ ПАДЕНИИ
# =====================================================================

def demo_faulthandler() -> None:
    """
    faulthandler — дамп стека Python при падении или зависании.

    ЗАЧЕМ:
      - При segfault (ошибка в C-расширении) обычный Python
        не покажет traceback — программа просто упадёт.
      - faulthandler выводит стек Python на момент падения.
      - Помогает при отладке «зависаний» (deadlock, бесконечный цикл).
      - Можно включить по таймауту (если программа «висит» N секунд).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Отладка падений с C-расширениями (numpy, lxml, ctypes).
      - Продакшн-приложения: хотите узнать, что случилось.
      - Долгие скрипты с непонятными «зависаниями».

    КАК ВКЛЮЧИТЬ:
      - faulthandler.enable() — включить (по умолчанию в __main__ уже
        включён в некоторых сборках).
      - faulthandler.dump_traceback() — вывести стек по требованию.
      - faulthandler.dump_traceback_later(timeout) — дамп через N сек,
        если программа ещё работает.
      - faulthandler.register(signal) — дамп по сигналу (SIGUSR1).

    ПЕРЕМЕННАЯ ОКРУЖЕНИЯ:
      PYTHONFAULTHANDLER=1 python script.py — включить faulthandler.
    """
    print("\n" + "=" * 60)
    print("10. FAULTHANDLER")
    print("=" * 60)

    # -------------------------------------------------------------
    # dump_traceback — вывод стека по требованию
    # -------------------------------------------------------------
    # faulthandler.dump_traceback(file=sys.stderr, all_threads=True)
    # Выводит стек ВСЕХ потоков в file.
    # Полезно как «аварийный дамп» при диагностике.

    print("\n  dump_traceback (во временный файл):")
    # faulthandler пишет через файловый дескриптор (fileno),
    # поэтому io.StringIO здесь не подходит — нужен реальный файл.
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as stream:
        faulthandler.dump_traceback(file=stream, all_threads=False)
        stream.seek(0)
        output = stream.read()
    print(f"  стек (первые 200 символов): {output[:200]!r}...")

    # -------------------------------------------------------------
    # dump_traceback_later — дамп по таймауту
    # -------------------------------------------------------------
    # faulthandler.dump_traceback_later(timeout, repeat=False,
    #                                    file=sys.stderr, exit=False)
    # Через `timeout` секунд выведет стек. Если exit=True —
    # завершит процесс (полезно для watchdog).
    #
    # В демо НЕ используем (это влияет на процесс).
    print("\n  dump_traceback_later(timeout=60) — дамп через 60 сек.")
    print("  В демо не вызываем (глобальный эффект).")

    # -------------------------------------------------------------
    # register — дамп по сигналу
    # -------------------------------------------------------------
    # faulthandler.register(signum, file=sys.stderr, all_threads=True,
    #                       chain=False)
    # По сигналу (SIGUSR1 на Unix) выводит стек.
    # Удобно: «отправить SIGUSR1 процессу — получить стек».
    #
    # На Windows register() недоступен.
    print("\n  register(SIGUSR1) — дамп по сигналу (Unix).")
    print("  Отправить сигнал: kill -USR1 <pid>")

    # -------------------------------------------------------------
    # enable / disable
    # -------------------------------------------------------------
    # faulthandler.enable(file=sys.stderr, all_threads=True) — включить.
    # faulthandler.disable() — выключить.
    # faulthandler.is_enabled() — проверка.
    print(f"\n  faulthandler.is_enabled() = {faulthandler.is_enabled()}")

    # -------------------------------------------------------------
    # ВАЖНО
    # -------------------------------------------------------------
    print("\n  Правила:")
    print("  1. Включайте в проде (PYTHONFAULTHANDLER=1) — спасёт при segfault.")
    print("  2. dump_traceback_later — watchdog для зависаний.")
    print("  3. register(SIGUSR1) — «аварийный выключатель» для диагностики.")
    print("  4. На Windows register() недоступен — только enable/dump.")


# =====================================================================
# РАЗДЕЛ 11. TRACE — ТРАССИРОВКА ВЫПОЛНЕНИЯ
# =====================================================================

def demo_trace() -> None:
    """
    trace — трассировка выполнения: какие строки выполнялись,
    какие функции вызывались.

    ЗАЧЕМ:
      - Понять, какие ветки кода реально выполнялись.
      - Покрытие кода (coverage) — какие строки не тронуты.
      - Отладка «почему это выполнилось?».

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Анализ покрытия (альтернатива coverage.py для простых случаев).
      - Понимание потока выполнения.
      - Поиск «мёртвого кода».

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Продакшн (большой overhead).
      - Сложные проекты — coverage.py / pytest-cov лучше.
    """
    print("\n" + "=" * 60)
    print("11. TRACE")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОГРАММНАЯ ТРАССИРОВКА
    # -------------------------------------------------------------
    # trace.Trace(count=True, trace=True, ignoredirs=None)
    # .runfunc(func, *args, **kwargs) — выполнить функцию.
    # .run(code) — выполнить код (строку).
    # .results() — Counter с результатами: (filename, lineno) → count.
    # .counts — счётчики вызовов функций.

    def work(x: int) -> int:
        if x > 0:
            return x * 2
        return -x

    tracer = trace.Trace(
        count=True,      # считать выполнения строк.
        trace=False,     # НЕ печатать каждую строку (иначе огромный вывод!).
        ignoredirs=[sys.prefix, sys.exec_prefix],   # игнорировать stdlib.
    )

    # runfunc — выполнить функцию.
    tracer.runfunc(work, 5)

    # -------------------------------------------------------------
    # РЕЗУЛЬТАТЫ
    # -------------------------------------------------------------
    # .results() — (counts, callers).
    # counts — Counter: (filename, lineno) → number_of_hits.
    # callers — dict: func → dict of callers.
    results = tracer.results()
    counts = results.counts

    print(f"  всего уникальных строк выполнено: {len(counts)}")
    print("\n  первые 5 строк с count:")
    for (filename, lineno), count in list(counts.items())[:5]:
        print(f"    {filename}:{lineno} → {count}")

    # -------------------------------------------------------------
    # ИЗ КОМАНДНОЙ СТРОКИ
    # -------------------------------------------------------------
    # python -m trace --count script.py        — подсчёт выполнений.
    # python -m trace --trace script.py        — печать каждой строки.
    # python -m trace --count --report script.py
    # python -m trace --count -C . script.py   — coverage в текущей папке.
    print("\n  Из командной строки:")
    print("    python -m trace --count script.py")
    print("    python -m trace --trace script.py")
    print("    python -m trace --count --report script.py")

    # -------------------------------------------------------------
    # ВАЖНО
    # -------------------------------------------------------------
    print("\n  Правила:")
    print("  1. trace медленнее обычного выполнения (5-20x).")
    print("  2. Для покрытия в реальных проектах — pytest-cov/coverage.py.")
    print("  3. trace удобен для маленьких скриптов и «что выполнилось?».")


# =====================================================================
# РАЗДЕЛ 12. SYS.SETTRACE — НИЗКОУРОВНЕВАЯ ТРАССИРОВКА
# =====================================================================

def demo_settrace() -> None:
    """
    sys.settrace — низкоуровневая трассировка выполнения.

    ЗАЧЕМ:
      - Написать свой отладчик/профайлер.
      - Понять, как работают pdb, trace, coverage.
      - Экстремальная отладка (отслеживание каждого события).

    КАК РАБОТАЕТ:
      - sys.settrace(func) — установить глобальный хук.
      - func(frame, event, arg) вызывается на каждое событие:
        - 'call'     — вызов функции.
        - 'line'     — выполнение строки.
        - 'return'   — возврат из функции.
        - 'exception' — исключение.
        - 'opcode'   — каждый байткод (очень медленно!).
      - Возврат func определяет, что трассировать внутри.
      - sys.settrace(None) — снять трассировку.

    ВАЖНО:
      - ОГРОМНОЕ замедление (10-100x).
      - В реальных задачах используйте pdb/profile/trace —
        они построены поверх settrace/setprofile.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Написание собственного профайлера/отладчика.
      - Обучение (понять, как всё устроено).
      - Экстремальные случаи, где готовые инструменты не подходят.
    """
    print("\n" + "=" * 60)
    print("12. SYS.SETTRACE")
    print("=" * 60)

    # -------------------------------------------------------------
    # МИНИМАЛЬНЫЙ ПРИМЕР
    # -------------------------------------------------------------
    events_log: list = []

    def my_trace(frame, event, arg):
        """Хук трассировки: вызывается на каждое событие."""
        if event in ("call", "line", "return"):
            func_name = frame.f_code.co_name
            lineno = frame.f_lineno
            events_log.append((event, func_name, lineno))
        # Возвращаем себя — трассировать дальше.
        # Если вернуть None — трассировка в этой функции отключится.
        return my_trace

    def sample(n: int) -> int:
        result = n * 2
        return result

    # Устанавливаем трассировку.
    sys.settrace(my_trace)
    try:
        sample(5)
    finally:
        # ВСЕГДА снимаем трассировку — иначе весь код замедлится!
        sys.settrace(None)

    print(f"  событий записано: {len(events_log)}")
    print("  первые 8 событий:")
    for event, func, lineno in events_log[:8]:
        print(f"    {event:10} {func}() строка {lineno}")

    # -------------------------------------------------------------
    # ВАЖНО
    # -------------------------------------------------------------
    print("""
  ВАЖНО ПОМНИТЬ:

  1. sys.settrace — ГЛОБАЛЬНЫЙ эффект: замедляет ВЕСЬ код.
  2. ВСЕГДА снимайте: sys.settrace(None) в finally.
  3. Возврат None из хука — отключает трассировку в этой функции
     (полезно для пропуска «скучных» модулей).
  4. Есть sys.setprofile — аналог, но для событий call/return
     (без line) — быстрее, используется профайлерами.
  5. Для реальной работы:
       - pdb — отладка;
       - cProfile — профилирование;
       - trace/coverage — покрытие;
       - sys.settrace — только для «своих» инструментов.
""")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """Прогоняет все демонстрации подряд."""
    print("=" * 60)
    print("ИНТРОСПЕКЦИЯ И ОТЛАДКА — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    demo_pprint()
    demo_inspect()
    demo_traceback()
    demo_pdb()
    demo_timeit()
    demo_cprofile()
    demo_pstats()
    demo_doctest()
    demo_warnings()
    demo_faulthandler()
    demo_trace()
    demo_settrace()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
