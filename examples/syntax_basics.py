# -*- coding: utf-8 -*-
"""
====================================================================
СИНТАКСИС PYTHON — ПОДРОБНЫЙ СПРАВОЧНИК ОТ ПЕРЕМЕННЫХ ДО ФУНКЦИЙ
====================================================================
ООП (классы, наследование, магические методы) — в отдельном файле.

Разделы:
   1.  Переменные и базовые типы
   2.  Числа (int, float, complex) и арифметика
   3.  Строки: создание, индексация, методы, форматирование
   4.  Логический тип и None. Truthiness
   5.  Списки (list)
   6.  Кортежи (tuple)
   7.  Множества (set, frozenset)
   8.  Словари (dict)
   9.  Операторы (все виды)
   10. Условия (if/elif/else, match/case, тернарный)
   11. Циклы (for, while, break, continue, else)
   12. Comprehension (list/dict/set/generator)
   13. Функции (def, параметры, *args/**kwargs, lambda,
                   замыкания, декораторы, аннотации)
   14. Исключения (try/except/else/finally, raise, assert)
   15. Контекстные менеджеры (with)
   16. Итераторы и генераторы (iter/next/yield)
   17. Срезы (slicing) и распаковка (unpacking)
   18. Встроенные функции: обзор
   19. Область видимости (local/global/nonlocal)
   20. Ввод/вывод (input, print)

Запуск:
    python syntax_basics.py
====================================================================
"""

import sys
import math


# =====================================================================
# 1. ПЕРЕМЕННЫЕ И БАЗОВЫЕ ТИПЫ
# =====================================================================
def section_01_variables() -> None:
    """
    ПЕРЕМЕННЫЕ — это имена, ссылающиеся на объекты в памяти.

    ВАЖНО: в Python переменная — это НЕ «коробка с типом»,
    а ЯРЛЫЧОК на объект. Тип принадлежит ОБЪЕКТУ, не имени.
    Это называется «динамическая типизация»:

        x = 5          # x указывает на int
        x = "hello"    # теперь x указывает на str — тот же объект x
    """
    print("\n" + "=" * 60)
    print("1. ПЕРЕМЕННЫЕ И БАЗОВЫЕ ТИПЫ")
    print("=" * 60)

    # ---------- Создание переменных ----------
    # Оператор = — это ПРИСВОЕНИЕ (не сравнение!).
    # Сравнение — это ==.
    x = 42
    name = "Иван"
    is_active = True
    price = 19.99
    nothing = None

    # type(obj) — вернуть тип объекта (сам тип — тоже объект).
    print(f"  x = {x}, type = {type(x).__name__}")
    print(f"  name = {name!r}, type = {type(name).__name__}")
    print(f"  is_active = {is_active}, type = {type(is_active).__name__}")
    print(f"  price = {price}, type = {type(price).__name__}")
    print(f"  nothing = {nothing}, type = {type(nothing).__name__}")

    # ---------- Множественное присваивание ----------
    # Одна строка — несколько переменных.
    a = b = c = 0
    print(f"\n  a=b=c=0 -> a={a}, b={b}, c={c}")

    # Кортежное присваивание (распаковка).
    # Справа — кортеж, слева — столько же имён.
    x, y = 10, 20
    print(f"  x, y = 10, 20 -> x={x}, y={y}")

    # Обмен значений БЕЗ временной переменной.
    # Классический питоновский приём.
    x, y = y, x
    print(f"  после x, y = y, x -> x={x}, y={y}")

    # Распаковка со звёздочкой: *rest берёт всё «лишнее».
    first, *middle, last = [1, 2, 3, 4, 5]
    print(f"  first={first}, middle={middle}, last={last}")

    # ---------- Константы ----------
    # В Python нет «настоящих» констант.
    # По соглашению КОНСТАНТЫ пишут ЗАГЛАВНЫМИ буквами.
    MAX_SIZE = 1024
    PI = 3.14159
    print(f"\n  MAX_SIZE = {MAX_SIZE}, PI = {PI}")

    # ---------- Удаление переменной ----------
    temp = "временная"
    del temp
    # После del обращение к temp вызовет NameError.
    # print(temp)  # NameError: name 'temp' is not defined

    # ---------- Проверка типа ----------
    # isinstance(obj, type) — «является ли obj экземпляром типа?»
    # Работает с кортежем типов: isinstance(x, (int, float)).
    # В отличие от type(x) == int, учитывает наследование.
    print(f"\n  isinstance(42, int) = {isinstance(42, int)}")
    print(f"  isinstance(42, (int, float)) = {isinstance(42, (int, float))}")
    print(f"  isinstance('hi', int) = {isinstance('hi', int)}")

    # ---------- id() и hash() ----------
    # id(obj) — уникальный идентификатор объекта (адрес в памяти).
    # hash(obj) — хеш (для неизменяемых объектов).
    # Равные неизменяемые объекты имеют одинаковый хеш.
    print(f"\n  id(x) = {id(x)}  (уникальный адрес)")
    print(f"  hash('hello') = {hash('hello')}")


# =====================================================================
# 2. ЧИСЛА
# =====================================================================
def section_02_numbers() -> None:
    """
    Три числовых типа: int, float, complex.

    int   — целые числа ПРОИЗВОЛЬНОЙ точности (не переполняются!).
    float — числа с плавающей точкой (двоичные дроби, ~15-17
            значащих цифр, ЕСТЬ погрешность).
    complex — комплексные числа (a + bj).
    """
    print("\n" + "=" * 60)
    print("2. ЧИСЛА")
    print("=" * 60)

    # ---------- int ----------
    n1 = 42
    n2 = -17
    # Подчёркивания для читаемости (не влияют на значение).
    big = 1_000_000_000
    # Разные системы счисления:
    hex_num = 0xFF         # 255 (шестнадцатеричное, префикс 0x)
    oct_num = 0o755        # 493 (восьмеричное, префикс 0o)
    bin_num = 0b1010       # 10  (двоичное, префикс 0b)
    print(f"  int: {n1}, {n2}, {big}, 0xFF={hex_num}, 0o755={oct_num}, 0b1010={bin_num}")

    # int бесконечно большой — нет переполнения!
    huge = 10 ** 100
    print(f"  10**100 = {huge}")
    # Обратно в строку.
    print(f"  str(10**100) длина = {len(str(huge))} цифр")

    # ---------- float ----------
    f1 = 3.14
    f2 = -0.5
    # Экспоненциальная запись:
    f3 = 1.5e3     # 1500.0
    f4 = 2e-4      # 0.0002
    print(f"\n  float: {f1}, {f2}, 1.5e3={f3}, 2e-4={f4}")

    # ВАЖНО: float — двоичные дроби, есть погрешность!
    print(f"\n  0.1 + 0.2 = {0.1 + 0.2}")              # 0.30000000000000004
    print(f"  0.1 + 0.2 == 0.3? {0.1 + 0.2 == 0.3}")   # False!
    # Сравнение float — через math.isclose или абсолютную погрешность.
    print(f"  math.isclose(0.1+0.2, 0.3) = {math.isclose(0.1 + 0.2, 0.3)}")

    # ---------- complex ----------
    # complex(a, b) или a + bj (буква j, не i).
    c1 = 3 + 4j
    c2 = complex(3, 4)
    print(f"\n  complex: {c1} == {c2}")
    print(f"  real = {c1.real}, imag = {c1.imag}")
    print(f"  abs(3+4j) = {abs(c1)}")   # модуль (5.0)

    # ---------- Арифметические операторы ----------
    a, b = 17, 5
    print(f"\n  a={a}, b={b}:")
    print(f"    a + b  = {a + b}")        # сложение
    print(f"    a - b  = {a - b}")        # вычитание
    print(f"    a * b  = {a * b}")        # умножение
    print(f"    a / b  = {a / b}")        # деление — ВСЕГДА float!
    print(f"    a // b = {a // b}")       # целочисленное деление (вниз)
    print(f"    a % b  = {a % b}")        # остаток от деления
    print(f"    a ** b = {a ** b}")       # возведение в степень

    # Особенности:
    # - Деление / всегда float: 4/2 = 2.0
    # - // округляет ВНИЗ (к -∞), не к нулю: -7//2 = -4
    # - % знак совпадает со знаком делителя: -7%2 = 1
    print(f"\n  -7 // 2 = {-7 // 2}  (округление вниз!)")
    print(f"  -7 % 2  = {-7 % 2}   (знак делителя)")

    # ---------- Встроенные функции для чисел ----------
    print(f"\n  abs(-5)         = {abs(-5)}")
    print(f"  round(3.14159, 2) = {round(3.14159, 2)}")
    print(f"  pow(2, 10)      = {pow(2, 10)}  (== 2 ** 10)")
    print(f"  divmod(17, 5)   = {divmod(17, 5)}  (частное и остаток)")
    print(f"  max(1,2,3)      = {max(1, 2, 3)}")
    print(f"  min(1,2,3)      = {min(1, 2, 3)}")
    print(f"  sum([1,2,3])    = {sum([1, 2, 3])}")

    # ---------- Преобразования ----------
    print(f"\n  int('42')       = {int('42')}")
    print(f"  int('ff', 16)   = {int('ff', 16)}  (из hex)")
    print(f"  float('3.14')   = {float('3.14')}")
    print(f"  int(3.99)       = {int(3.99)}   (отбрасывает дробную часть)")

    # ---------- Специальные значения float ----------
    print(f"\n  float('inf')    = {float('inf')}")
    print(f"  float('-inf')   = {float('-inf')}")
    print(f"  float('nan')    = {float('nan')}")
    print(f"  math.isinf(inf) = {math.isinf(float('inf'))}")
    print(f"  math.isnan(nan) = {math.isnan(float('nan'))}")

    # NaN не равен сам себе!
    nan = float('nan')
    print(f"  nan == nan?     = {nan == nan}  (False!)")


# =====================================================================
# 3. СТРОКИ
# =====================================================================
def section_03_strings() -> None:
    """
    Строки — неизменяемые последовательности Unicode-символов.

    ВАЖНО: строки НЕИЗМЕНЯЕМЫ. Все «изменяющие» методы
    возвращают НОВУЮ строку.
    """
    print("\n" + "=" * 60)
    print("3. СТРОКИ")
    print("=" * 60)

    # ---------- Создание ----------
    s1 = 'одинарные кавычки'
    s2 = "двойные кавычки"
    # Тройные кавычки — многострочные строки и docstring'и.
    s3 = """Многострочная
строка"""
    print(f"  s1 = {s1!r}")
    print(f"  s2 = {s2!r}")
    print(f"  s3 = {s3!r}")

    # Сырые строки (raw): префикс r — escape-последовательности
    # НЕ обрабатываются. Нужно для regex, путей Windows.
    raw = r"C:\Users\name\n"
    print(f"  raw = {raw!r}")

    # Обычная строка с escape-последовательностями:
    #   \n — перевод строки
    #   \t — табуляция
    #   \\ — обратный слеш
    #   \" — кавычка
    #   \xNN — hex-код символа
    #   \uNNNN — Unicode
    esc = "строка\nс\tтабуляцией"
    print(f"  esc = {esc!r}")

    # ---------- Конкатенация и повторение ----------
    print(f"\n  'a' + 'b' = {'a' + 'b'}")
    print(f"  'ab' * 3  = {'ab' * 3}")

    # Неявная конкатенация соседних литералов:
    joined = "один" "два"   # -> "одиндва"
    print(f"  'один' 'два' = {joined!r}")

    # ---------- Длина и индексация ----------
    s = "Python"
    print(f"\n  len('{s}') = {len(s)}")
    # Положительные индексы с 0:
    print(f"  s[0]={s[0]}, s[1]={s[1]}, s[5]={s[5]}")
    # Отрицательные индексы с конца:
    print(f"  s[-1]={s[-1]}, s[-2]={s[-2]}")

    # Индексация по индексу вне диапазона → IndexError.

    # ---------- Срезы (slicing) ----------
    # s[start:stop:step] — от start (вкл.) до stop (не вкл.) с шагом step.
    # Все части опциональны.
    print(f"\n  s[0:3]   = {s[0:3]!r}")    # 'Pyt'
    print(f"  s[:3]    = {s[:3]!r}")     # 'Pyt'
    print(f"  s[3:]    = {s[3:]!r}")     # 'hon'
    print(f"  s[:]     = {s[:]!r}")      # 'Python' (копия)
    print(f"  s[::2]   = {s[::2]!r}")     # 'Pto'
    print(f"  s[::-1]  = {s[::-1]!r}")    # 'nohtyP' (разворот!)
    # Срез НИКОГДА не падает по индексу — просто вернёт что есть.

    # ---------- Основные методы ----------
    s = "  Hello World  "
    # upper / lower / title / capitalize / swapcase
    print(f"\n  upper:       {'hello'.upper()!r}")
    print(f"  lower:       {'HELLO'.lower()!r}")
    print(f"  title:       {'hello world'.title()!r}")
    print(f"  capitalize:  {'hello world'.capitalize()!r}")
    print(f"  swapcase:    {'Hello'.swapcase()!r}")

    # strip / lstrip / rstrip — удалить пробелы (или указанные символы).
    print(f"\n  strip:       {s.strip()!r}")
    print(f"  lstrip:      {s.lstrip()!r}")
    print(f"  rstrip:      {s.rstrip()!r}")
    print(f"  strip('*'):  {'**hi**'.strip('*')!r}")

    # replace(old, new, count=-1) — заменить подстроку.
    print(f"\n  replace:     {'hello world'.replace('o', '0')!r}")
    print(f"  replace count: {'aaa'.replace('a', 'b', 2)!r}")

    # find / rfind — найти подстроку (-1 если не найдено).
    # index / rindex — то же, но бросают ValueError.
    print(f"\n  find('o'):   {'hello'.find('o')!r}")     # 4
    print(f"  rfind('l'):  {'hello'.rfind('l')!r}")   # 3
    print(f"  index('e'):  {'hello'.index('e')!r}")   # 1
    print(f"  find('z'):   {'hello'.find('z')!r}")   # -1 (не найдено)

    # startswith / endswith — проверка префикса/суффикса.
    print(f"\n  startswith('He'): {'Hello'.startswith('He')}")
    print(f"  endswith('lo'):   {'Hello'.endswith('lo')}")
    # Можно кортеж вариантов:
    print(f"  startswith(('A','B')): {'Hello'.startswith(('A', 'B'))}")

    # split / rsplit / splitlines — разбиение на части.
    print(f"\n  split:       {'a,b,c'.split(',')}")
    print(f"  split max:   {'a,b,c,d'.split(',', 2)}")  # максимум 2 разреза
    print(f"  rsplit:      {'a,b,c,d'.rsplit(',', 2)}")
    print(f"  splitlines:  {'a\\nb\\nc'.splitlines()}")
    # Без аргумента split() режет по ЛЮБЫМ пробелам (и схлопывает их):
    print(f"  split():     {'a  b\\tc'.split()}")

    # join(iterable) — склеить последовательность через разделитель.
    # Классика: ', '.join(['a', 'b', 'c']).
    print(f"\n  ','.join:    {','.join(['a', 'b', 'c'])!r}")
    print(f"  ''.join:     {''.join(['a', 'b', 'c'])!r}")

    # count — сколько раз встретилось.
    print(f"\n  count('l'):  {'hello'.count('l')}")

    # is* методы — проверки.
    print(f"\n  isdigit:     {'123'.isdigit()}")
    print(f"  isalpha:     {'abc'.isalpha()}")
    print(f"  isalnum:     {'abc123'.isalnum()}")
    print(f"  isspace:     {'   '.isspace()}")
    print(f"  isupper:     {'ABC'.isupper()}")
    print(f"  islower:     {'abc'.islower()}")

    # zfill / ljust / rjust / center — выравнивание.
    print(f"\n  zfill(5):    {'42'.zfill(5)!r}")
    print(f"  ljust(6,'.'):{'hi'.ljust(6, '.')!r}")
    print(f"  rjust(6,'.'):{'hi'.rjust(6, '.')!r}")
    print(f"  center(6):   {'hi'.center(6, '.')!r}")

    # ---------- Форматирование: f-strings (рекомендуется!) ----------
    name = "Иван"
    age = 30
    price = 1234.5678

    # f-строка: префикс f, внутри {выражения}.
    print(f"\n  f'Привет, {name}!'           = {'Привет, ' + name + '!'!r}")
    print(f"  f'Мне {age} лет'              = {f'Мне {age} лет'!r}")

    # Внутри {} можно любые выражения:
    print(f"  f'2+2={2+2}'                  = {f'2+2={2+2}'!r}")

    # Форматирование чисел:
    #   :.2f  — 2 знака после точки
    #   :,    — разделитель тысяч
    #   :05d  — 5 цифр, ведущие нули
    #   :>10  — выравнивание вправо в 10 символах
    #   :<10  — влево
    #   :^10  — по центру
    print(f"\n  {price:.2f}   -> {price:.2f}")
    print(f"  {price:,.2f}  -> {price:,.2f}")
    print(f"  {42:05d}     -> {42:05d}")
    print(f"  {name:>10}  -> {name:>10}")
    print(f"  {name:<10}  -> {name:<10}")
    print(f"  {name:^10}  -> {name:^10}")

    # = для отладки: f'{x=}' → 'x=42'.
    x = 42
    print(f"\n  f'{{x=}}' -> {f'{x=}'}")

    # ---------- .format() (старый стиль) ----------
    # {} — позиционные аргументы.
    # {0}, {1} — по индексу.
    # {name} — именованные.
    print(f"\n  .format(): {'{}, {}'.format('a', 'b')!r}")
    print(f"  позиции:   {'{1}-{0}'.format('a', 'b')!r}")
    print(f"  именованные: {'{name} {age}'.format(name='Иван', age=30)!r}")
    print(f"  формат:    {'{:.2f}'.format(3.14159)!r}")

    # ---------- %-форматирование (legacy) ----------
    # %s — строка, %d — целое, %f — float.
    print(f"\n  %-стиль:   {'Привет, %s! %d лет' % ('Иван', 30)!r}")
    print(f"  %-формат:  {'%.2f' % 3.14159!r}")

    # ---------- Неизменяемость ----------
    # Строки нельзя менять по индексу:
    try:
        s = "hello"
        s[0] = "H"   # TypeError!
    except TypeError as exc:
        print(f"\n  s[0]='H' → {type(exc).__name__}: {exc}")
    # «Изменение» = создание новой строки:
    s = "H" + s[1:]
    print(f"  s = 'H' + s[1:] -> {s!r}")


# =====================================================================
# 4. BOOL И NONE. TRUTHINESS
# =====================================================================
def section_04_bool_none() -> None:
    """
    bool — логический тип: True / False.
    None — «ничего», «нет значения».

    TRUTHINESS: любое значение в логическом контексте
    (if, while, and/or/not, bool()) сводится к True/False:
      ЛОЖНЫЕ: False, None, 0, 0.0, '', [], (), {}, set(), range(0)
      ИСТИННЫЕ: всё остальное
    """
    print("\n" + "=" * 60)
    print("4. BOOL И NONE. TRUTHINESS")
    print("=" * 60)

    # ---------- bool ----------
    t = True
    f = False
    print(f"  True = {t}, False = {f}")

    # bool — подкласс int: True == 1, False == 0.
    print(f"  True + 1 = {True + 1}")
    print(f"  True == 1? {True == 1}")
    print(f"  False == 0? {False == 0}")

    # ---------- None ----------
    nothing = None
    print(f"\n  None = {nothing}, type = {type(nothing).__name__}")
    # None — синглтон: любой None — это один и тот же объект.
    print(f"  None is None? {None is None}")
    # Проверка на None — через is, а не ==.
    print(f"  nothing is None? {nothing is None}")

    # ---------- bool() и truthiness ----------
    # bool(x) — привести к True/False.
    print("\n  bool() и truthiness:")
    falsy = [False, None, 0, 0.0, 0j, "", [], (), {}, set(), frozenset()]
    for v in falsy:
        print(f"    bool({v!r:<12}) = {bool(v)}")

    # Классические идиомы:
    # Проверка «список пуст»:
    items: list = []
    if not items:                    # True, если пусто
        print("\n  not items -> список пуст")
    # Проверка «список не пуст»:
    if items:
        print("  items не пуст")
    else:
        print("  items пуст (ветка else)")

    # ---------- None в функциях ----------
    # None — значение по умолчанию для «нет аргумента».
    # Функция без return возвращает None.
    def do_nothing():
        pass
    print(f"\n  do_nothing() = {do_nothing()}")


# =====================================================================
# 5. СПИСКИ (LIST)
# =====================================================================
def section_05_lists() -> None:
    """
    list — упорядоченная ИЗМЕНЯЕМАЯ коллекция.
    Может содержать разные типы, допускает дубликаты.

    Операции в конце (append/pop) — O(1).
    Операции в начале (insert(0)/pop(0)) — O(n) (сдвиг).
    Поиск по значению — O(n).
    Доступ по индексу — O(1).
    """
    print("\n" + "=" * 60)
    print("5. СПИСКИ (LIST)")
    print("=" * 60)

    # ---------- Создание ----------
    empty = []
    nums = [1, 2, 3, 4, 5]
    mixed = [1, "two", 3.0, True, None, [1, 2]]
    # list() из другого итерируемого:
    from_range = list(range(5))           # [0, 1, 2, 3, 4]
    from_str = list("abc")                 # ['a', 'b', 'c']
    from_tuple = list((1, 2, 3))           # [1, 2, 3]
    print(f"  nums = {nums}")
    print(f"  mixed = {mixed}")
    print(f"  list(range(5)) = {from_range}")
    print(f"  list('abc') = {from_str}")
    print(f"  list((1,2,3)) = {from_tuple}")

    # ---------- Индексация и срезы ----------
    print(f"\n  nums[0] = {nums[0]}, nums[-1] = {nums[-1]}")
    print(f"  nums[1:4] = {nums[1:4]}")       # [2, 3, 4]
    print(f"  nums[::-1] = {nums[::-1]}")     # разворот
    print(f"  nums[::2] = {nums[::2]}")       # [1, 3, 5]

    # ---------- Изменение ----------
    # list ИЗМЕНЯЕМ: можно менять по индексу.
    nums[0] = 100
    print(f"\n  после nums[0] = 100: {nums}")

    # Срез тоже можно присвоить — и длина изменится!
    nums[1:3] = [20, 30, 40, 50]   # 2 элемента заменены 4
    print(f"  после nums[1:3] = [20,30,40,50]: {nums}")

    # ---------- Методы ----------
    lst = [3, 1, 4, 1, 5, 9, 2, 6]

    # append — добавить ОДИН элемент в конец (O(1)).
    lst.append(10)
    print(f"\n  append(10): {lst}")

    # extend — добавить ВСЕ элементы итерируемого (O(k)).
    lst.extend([11, 12])
    print(f"  extend([11, 12]): {lst}")

    # insert(index, value) — вставить по индексу (O(n)).
    lst.insert(0, 0)
    print(f"  insert(0, 0): {lst}")

    # remove(value) — удалить ПЕРВОЕ вхождение (O(n)).
    # Если нет — ValueError.
    lst.remove(0)
    print(f"  remove(0): {lst}")

    # pop(index=-1) — удалить и ВЕРНУТЬ по индексу (O(1) для конца).
    last = lst.pop()
    print(f"  pop() вернул {last}, список: {lst}")
    first = lst.pop(0)
    print(f"  pop(0) вернул {first}, список: {lst}")

    # index(value) — индекс первого вхождения (ValueError если нет).
    print(f"  index(1): {lst.index(1)}")

    # count(value) — сколько раз встретилось.
    print(f"  count(1): {lst.count(1)}")

    # sort — сортировка НА МЕСТЕ (возвращает None!).
    lst2 = [3, 1, 4, 1, 5]
    lst2.sort()
    print(f"\n  sort(): {lst2}")
    # sort(reverse=True) — по убыванию.
    lst2.sort(reverse=True)
    print(f"  sort(reverse=True): {lst2}")
    # sort(key=func) — сортировка по ключу.
    words = ["apple", "fig", "banana"]
    words.sort(key=len)
    print(f"  sort(key=len): {words}")

    # reverse — развернуть НА МЕСТЕ.
    lst2.reverse()
    print(f"  reverse(): {lst2}")

    # clear — очистить.
    temp = [1, 2, 3]
    temp.clear()
    print(f"  clear(): {temp}")

    # copy — поверхностная копия.
    a = [1, 2, 3]
    b = a.copy()          # то же, что a[:] или list(a)
    b.append(4)
    print(f"\n  a={a}, b={b}  (независимы)")

    # ---------- ВАЖНО: копия поверхностная ----------
    # Для вложенных списков изменения затронут оригинал!
    nested = [[1, 2], [3, 4]]
    shallow = nested.copy()
    shallow[0].append(99)
    print(f"  nested={nested} (изменился!)")
    # Для глубокой копии — copy.deepcopy().

    # ---------- Проверка вхождения ----------
    print(f"\n  3 in [1,2,3]: {3 in [1, 2, 3]}")
    print(f"  4 not in [1,2,3]: {4 not in [1, 2, 3]}")

    # ---------- Конкатенация и повторение ----------
    print(f"\n  [1,2] + [3,4] = {[1, 2] + [3, 4]}")
    print(f"  [0] * 5 = {[0] * 5}")
    # ВНИМАНИЕ: [[0]] * 3 — три ссылки на ОДИН список!
    bad = [[0]] * 3
    bad[0].append(1)
    print(f"  [[0]]*3 после мутации: {bad}  (все три одинаковые!)")

    # ---------- Сортировка без изменения: sorted ----------
    original = [3, 1, 2]
    new = sorted(original)
    print(f"\n  sorted(original): {new}, original: {original}")


# =====================================================================
# 6. КОРТЕЖИ (TUPLE)
# =====================================================================
def section_06_tuples() -> None:
    """
    tuple — упорядоченная НЕИЗМЕНЯЕМАЯ коллекция.

    В отличие от list:
      - НЕЛЬЗЯ менять после создания.
      - ХЕШИРУЕМ (если элементы хешируемы) → может быть ключом dict.
      - Чуть быстрее и легче.
      - Может использоваться как «запись» (координаты, пары значений).
    """
    print("\n" + "=" * 60)
    print("6. КОРТЕЖИ (TUPLE)")
    print("=" * 60)

    # ---------- Создание ----------
    empty = ()
    single = (42,)          # ЗАПЯТАЯ ОБЯЗАТЕЛЬНА для 1 элемента!
    single_no_paren = 42,   # то же самое
    nums = (1, 2, 3)
    no_parens = 1, 2, 3     # скобки опциональны
    from_list = tuple([1, 2, 3])
    print(f"  empty = {empty}")
    print(f"  single = {single}  (type: {type(single).__name__})")
    print(f"  single_no_paren = {single_no_paren}")
    print(f"  nums = {nums}")
    print(f"  no_parens = {no_parens}")
    print(f"  tuple([1,2,3]) = {from_list}")

    # ВАЖНО: без запятой (42) — это int, не tuple.
    not_tuple = (42)
    print(f"  (42) type = {type(not_tuple).__name__}  (не кортеж!)")

    # ---------- Индексация и срезы (как у list) ----------
    print(f"\n  nums[0] = {nums[0]}, nums[-1] = {nums[-1]}")
    print(f"  nums[1:] = {nums[1:]}")
    print(f"  nums[::-1] = {nums[::-1]}")

    # ---------- Неизменяемость ----------
    try:
        nums[0] = 100
    except TypeError as exc:
        print(f"\n  nums[0]=100 → {type(exc).__name__}: {exc}")

    # ---------- Распаковка ----------
    # Классическое использование: вернуть несколько значений.
    point = (3, 4)
    x, y = point
    print(f"\n  x, y = (3, 4) -> x={x}, y={y}")

    # Распаковка со звёздочкой:
    first, *rest = (1, 2, 3, 4, 5)
    print(f"  first={first}, rest={rest}")

    # Обмен через кортеж:
    a, b = 1, 2
    a, b = b, a
    print(f"  обмен: a={a}, b={b}")

    # ---------- Методы (их всего два!) ----------
    t = (1, 2, 3, 2, 4, 2)
    print(f"\n  t.count(2) = {t.count(2)}")
    print(f"  t.index(3) = {t.index(3)}")

    # ---------- Хешируемость ----------
    # Кортеж из хешируемых элементов — хешируем.
    key = (1, "a", True)
    d = {key: "значение"}
    print(f"\n  кортеж как ключ dict: {d}")

    # Но если внутри есть list — не хешируется:
    try:
        bad = (1, [2, 3])
        hash(bad)
    except TypeError as exc:
        print(f"  (1, [2, 3]) → {type(exc).__name__}: {exc}")

    # ---------- Когда использовать tuple vs list ----------
    # tuple: фиксированный набор, «запись», координаты, ключ словаря,
    #        возврат из функции, элементы разнородны.
    # list: динамический набор, однородные элементы, нужно менять.


# =====================================================================
# 7. МНОЖЕСТВА (SET, FROZENSET)
# =====================================================================
def section_07_sets() -> None:
    """
    set — НЕУПОРЯДОЧЕННАЯ коллекция УНИКАЛЬНЫХ элементов.
    frozenset — то же, но неизменяемое (хешируемое).

    ВАЖНО: set допускает только ХЕШИРУЕМЫЕ элементы
    (int, str, tuple из хешируемых). list/dict/set нельзя.
    """
    print("\n" + "=" * 60)
    print("7. МНОЖЕСТВА (SET, FROZENSET)")
    print("=" * 60)

    # ---------- Создание ----------
    # {} — это ПУСТОЙ СЛОВАРЬ, не set!
    # Пустое множество: set().
    empty = set()
    nums = {1, 2, 3, 4, 5}
    from_list = set([1, 2, 2, 3, 3, 3])   # дубликаты убираются
    from_str = set("hello")                # уникальные символы
    print(f"  empty = {empty}")
    print(f"  nums = {nums}")
    print(f"  set([1,2,2,3,3,3]) = {from_list}")
    print(f"  set('hello') = {from_str}")

    # frozenset — неизменяемое множество.
    fs = frozenset([1, 2, 3])
    print(f"  frozenset = {fs}")

    # ---------- Основные операции ----------
    s = {1, 2, 3}

    # add — добавить элемент (если уже есть — ничего).
    s.add(4)
    print(f"\n  add(4): {s}")

    # remove — удалить (KeyError если нет).
    s.remove(1)
    print(f"  remove(1): {s}")

    # discard — удалить, если есть (НЕ падает).
    s.discard(2)
    s.discard(999)   # нет — ок
    print(f"  discard(2), discard(999): {s}")

    # pop — удалить и вернуть СЛУЧАЙНЫЙ элемент.
    popped = s.pop()
    print(f"  pop() вернул {popped}, остаток: {s}")

    # clear — очистить.
    temp = {1, 2, 3}
    temp.clear()
    print(f"  clear(): {temp}")

    # ---------- Теоретико-множественные операции ----------
    a = {1, 2, 3, 4}
    b = {3, 4, 5, 6}

    # Объединение (union, |).
    print(f"\n  a | b (объединение)     = {a | b}")
    print(f"  a.union(b)              = {a.union(b)}")

    # Пересечение (intersection, &).
    print(f"  a & b (пересечение)     = {a & b}")
    print(f"  a.intersection(b)       = {a.intersection(b)}")

    # Разность (difference, -).
    print(f"  a - b (в a, но не в b)  = {a - b}")
    print(f"  a.difference(b)         = {a.difference(b)}")

    # Симметричная разность (xor, ^) — в одном, но не в обоих.
    print(f"  a ^ b (симм. разность)  = {a ^ b}")
    print(f"  a.symmetric_difference(b) = {a.symmetric_difference(b)}")

    # ---------- Отношения ----------
    c = {1, 2}
    print(f"\n  {{1,2}} <= a? {c <= a}  (подмножество)")
    print(f"  a >= {{1,2}}? {a >= c}  (надмножество)")
    print(f"  a.isdisjoint({{99}})? {a.isdisjoint({99})}  (не пересекаются)")

    # ---------- Проверка вхождения ----------
    # O(1)! В отличие от list (O(n)).
    print(f"\n  3 in a? {3 in a}")
    print(f"  99 in a? {99 in a}")

    # ---------- Неизменяемое множество ----------
    fs = frozenset([1, 2, 3])
    # fs.add(4) — AttributeError, frozenset нельзя менять.
    print(f"\n  frozenset | {{4}} = {fs | {4}}  (создаётся новый)")
    # frozenset можно использовать как ключ dict:
    d = {fs: "значение"}
    print(f"  frozenset как ключ: {d}")

    # ---------- Применение ----------
    # Классика: быстрое удаление дубликатов из списка.
    # ВНИМАНИЕ: порядок НЕ сохраняется!
    items = [3, 1, 2, 3, 1, 4, 2]
    unique = list(set(items))
    print(f"\n  list(set({items})) = {unique}  (порядок может отличаться)")
    # Если важен порядок — dict.fromkeys():
    unique_ordered = list(dict.fromkeys(items))
    print(f"  list(dict.fromkeys(...)) = {unique_ordered}  (порядок сохранён)")


# =====================================================================
# 8. СЛОВАРИ (DICT)
# =====================================================================
def section_08_dicts() -> None:
    """
    dict — коллекция пар «ключ → значение».

    Ключи:
      - должны быть ХЕШИРУЕМЫМИ (int, str, tuple, frozenset);
      - УНИКАЛЬНЫМИ.

    Значения: любые.

    С Python 3.7 dict сохраняет ПОРЯДОК вставки.
    Доступ по ключу, вставка, удаление — в среднем O(1).
    """
    print("\n" + "=" * 60)
    print("8. СЛОВАРИ (DICT)")
    print("=" * 60)

    # ---------- Создание ----------
    empty = {}
    user = {"name": "Иван", "age": 30, "city": "Москва"}
    # dict() из пар, kwargs, другого dict:
    d1 = dict([("a", 1), ("b", 2)])
    d2 = dict(x=10, y=20)                  # kwargs
    d3 = dict(user)                         # копия
    print(f"  user = {user}")
    print(f"  dict(pairs) = {d1}")
    print(f"  dict(x=10, y=20) = {d2}")

    # dict.fromkeys(iterable, value=None) — словарь из ключей.
    print(f"  dict.fromkeys(['a','b'], 0) = {dict.fromkeys(['a', 'b'], 0)}")

    # ---------- Доступ ----------
    print(f"\n  user['name'] = {user['name']}")
    # ВАЖНО: обращение к несуществующему ключу → KeyError.

    # get(key, default=None) — безопасное чтение.
    print(f"  user.get('name') = {user.get('name')}")
    print(f"  user.get('nope') = {user.get('nope')}")
    print(f"  user.get('nope', '—') = {user.get('nope', '—')}")

    # ---------- Изменение ----------
    user["age"] = 31           # изменить существующий
    user["email"] = "i@e.com"   # добавить новый
    print(f"\n  после изменений: {user}")

    # setdefault(key, default) — вернуть значение, а если ключа нет —
    # создать с default.
    # Классика: группировка в dict списков.
    groups: dict = {}
    groups.setdefault("fruits", []).append("apple")
    groups.setdefault("fruits", []).append("banana")
    groups.setdefault("veg", []).append("carrot")
    print(f"  setdefault: {groups}")

    # update(other) — слить с другим словарём.
    user.update({"city": "СПб", "phone": "123"})
    print(f"  после update: {user}")

    # ---------- Удаление ----------
    # pop(key, default) — удалить и вернуть значение.
    # Без default и без ключа → KeyError.
    age = user.pop("age")
    print(f"\n  pop('age') вернул {age}, осталось: {user}")

    # popitem() — удалить и вернуть ПОСЛЕДНЮЮ пару (LIFO).
    last = user.popitem()
    print(f"  popitem() вернул {last}")

    # del d[key] — удалить (KeyError если нет).
    del user["city"]
    print(f"  после del user['city']: {user}")

    # clear — очистить.
    temp = {"a": 1}
    temp.clear()
    print(f"  clear(): {temp}")

    # ---------- Просмотр ----------
    d = {"a": 1, "b": 2, "c": 3}
    # keys(), values(), items() — динамические «представления».
    print(f"\n  keys():   {list(d.keys())}")
    print(f"  values(): {list(d.values())}")
    print(f"  items():  {list(d.items())}")

    # Итерация:
    for k in d:                        # по ключам (по умолчанию)
        pass
    for k, v in d.items():             # по парам — самый частый способ
        pass

    # ---------- Проверка вхождения ----------
    print(f"\n  'a' in d? {'a' in d}")
    print(f"  1 in d?   {1 in d}  (проверяет КЛЮЧИ, не значения)")

    # ---------- Копия ----------
    d2 = d.copy()          # поверхностная
    d2["x"] = 99
    print(f"\n  d={d}, d2={d2}")

    # ---------- Слияние через | (Python 3.9+) ----------
    merged = {"a": 1} | {"b": 2} | {"a": 99}   # правый перекрывает
    print(f"  {{'a':1}} | {{'b':2}} | {{'a':99}} = {merged}")

    # ---------- Распаковка в аргументы ----------
    # **dict — распаковать в keyword-аргументы функции.
    def greet(name, age):
        return f"{name}, {age}"

    args = {"name": "Иван", "age": 30}
    print(f"\n  greet(**{{'name':'Иван','age':30}}) = {greet(**args)}")

    # ---------- Вложенные структуры ----------
    complex_data = {
        "users": [
            {"id": 1, "tags": ["a", "b"]},
            {"id": 2, "tags": ["c"]},
        ],
        "total": 2,
    }
    print(f"\n  вложенный доступ: {complex_data['users'][0]['tags'][1]}")


# =====================================================================
# 9. ОПЕРАТОРЫ
# =====================================================================
def section_09_operators() -> None:
    """
    Все виды операторов Python.
    """
    print("\n" + "=" * 60)
    print("9. ОПЕРАТОРЫ")
    print("=" * 60)

    # ---------- Арифметические ----------
    a, b = 10, 3
    print(f"  a+b={a+b}, a-b={a-b}, a*b={a*b}, a/b={a/b}")
    print(f"  a//b={a//b}, a%b={a%b}, a**b={a**b}")

    # ---------- Присваивание с операцией ----------
    x = 10
    x += 5      # x = x + 5
    print(f"\n  x=10; x+=5 → {x}")
    x -= 2      # 13
    x *= 2      # 26
    x //= 4     # 6
    x %= 4      # 2
    x **= 3     # 8
    print(f"  после цепочки: x={x}")

    # ---------- Сравнения ----------
    print(f"\n  5 == 5: {5 == 5}")
    print(f"  5 != 3: {5 != 3}")
    print(f"  5 > 3:  {5 > 3}")
    print(f"  5 >= 5: {5 >= 5}")
    print(f"  5 < 3:  {5 < 3}")
    print(f"  5 <= 3: {5 <= 3}")

    # Цепочки сравнений (в отличие от других языков!):
    # a < b < c означает (a < b) and (b < c).
    print(f"\n  1 < 5 < 10: {1 < 5 < 10}")
    print(f"  1 < 5 > 3:  {1 < 5 > 3}")

    # ---------- Логические ----------
    # and / or / not — короткое замыкание (short-circuit).
    # and: возвращает ПЕРВОЕ ложное или ПОСЛЕДНЕЕ (если все истинные).
    # or:  возвращает ПЕРВОЕ истинное или ПОСЛЕДНЕЕ (если все ложные).
    print(f"\n  True and False = {True and False}")
    print(f"  True or False  = {True or False}")
    print(f"  not True       = {not True}")

    # Возвращают не bool, а САМО ЗНАЧЕНИЕ:
    print(f"  'a' and 'b' = {'a' and 'b'!r}  (оба истинны — вернул последнее)")
    print(f"  '' and 'b'  = {'' and 'b'!r}   (первое ложно — вернул его)")
    print(f"  '' or 'b'   = {'' or 'b'!r}    (первое ложно — вернул второе)")
    print(f"  0 or None   = {0 or None!r}    (оба ложны — вернул последнее)")

    # Классика: значение по умолчанию.
    name = ""
    print(f"  name or 'аноним' = {name or 'аноним'!r}")

    # ---------- Тождественность (is / is not) ----------
    # is — тот же ли ОБЪЕКТ (сравнение id).
    # == — равны ли ЗНАЧЕНИЯ.
    # ВАЖНО: is только для None, True, False, и проверки «тот же объект».
    a = [1, 2, 3]
    b = [1, 2, 3]
    c = a
    print(f"\n  a == b: {a == b}  (равные значения)")
    print(f"  a is b: {a is b}  (разные объекты)")
    print(f"  a is c: {a is c}  (тот же объект)")

    # ---------- Принадлежность (in / not in) ----------
    print(f"\n  3 in [1,2,3]:   {3 in [1, 2, 3]}")
    print(f"  'a' in 'cat':   {'a' in 'cat'}")
    print(f"  'x' in {'a':1}:  {'a' in {'a': 1}}  (по ключам)")

    # ---------- Побитовые (для int) ----------
    x, y = 0b1100, 0b1010
    print(f"\n  x = 0b{x:04b}, y = 0b{y:04b}")
    print(f"  x & y  = 0b{x & y:04b}  (AND)")
    print(f"  x | y  = 0b{x | y:04b}  (OR)")
    print(f"  x ^ y  = 0b{x ^ y:04b}  (XOR)")
    print(f"  ~x     = {~x}            (NOT)")
    print(f"  x << 1 = 0b{x << 1:04b}  (сдвиг влево, *2)")
    print(f"  x >> 1 = 0b{x >> 1:04b}  (сдвиг вправо, //2)")

    # ---------- Тернарный оператор ----------
    # value_if_true if condition else value_if_false
    age = 20
    status = "взрослый" if age >= 18 else "ребёнок"
    print(f"\n  'взрослый' if age>=18 else 'ребёнок' = {status!r}")

    # ---------- Порядок операций (приоритет) ----------
    # 1. ()  — скобки
    # 2. **  — возведение
    # 3. +x, -x, ~x — унарные
    # 4. *, /, //, %
    # 5. +, -
    # 6. <<, >>
    # 7. &
    # 8. ^
    # 9. |
    # 10. ==, !=, <, >, <=, >=, is, in
    # 11. not
    # 12. and
    # 13. or
    print(f"\n  2 + 3 * 4 = {2 + 3 * 4}  (умножение раньше сложения)")
    print(f"  (2 + 3) * 4 = {(2 + 3) * 4}")


# =====================================================================
# 10. УСЛОВИЯ
# =====================================================================
def section_10_conditions() -> None:
    """
    Ветвление: if/elif/else, match/case, тернарный оператор.
    """
    print("\n" + "=" * 60)
    print("10. УСЛОВИЯ")
    print("=" * 60)

    # ---------- if / elif / else ----------
    age = 25
    if age < 18:
        category = "ребёнок"
    elif age < 65:
        category = "взрослый"
    else:
        category = "пожилой"
    print(f"  age=25 → category={category!r}")

    # Условие может быть любым выражением (truthiness):
    items: list = []
    if items:
        print("  items не пуст")
    else:
        print("  items пуст")

    # ---------- Логические связки ----------
    score = 85
    if score >= 80 and score <= 100:
        print(f"  score={score} в диапазоне 80-100")

    # Эквивалент через цепочку:
    if 80 <= score <= 100:
        print(f"  score={score} в диапазоне (через цепочку)")

    # or:
    role = "admin"
    if role == "admin" or role == "moderator":
        print(f"  role={role!r} имеет доступ")

    # Более питоновский способ — in:
    if role in ("admin", "moderator", "user"):
        print(f"  role={role!r} — известная роль")

    # not:
    is_banned = False
    if not is_banned:
        print("  пользователь не забанен")

    # ---------- Вложенные условия ----------
    age = 20
    has_license = True
    if age >= 18:
        if has_license:
            print("  можно водить")
        else:
            print("  нужны права")
    else:
        print("  рано")

    # Тот же пример с and:
    if age >= 18 and has_license:
        print("  можно водить (and)")

    # ---------- Тернарный оператор ----------
    # value_if_true if condition else value_if_false
    age = 20
    status = "совершеннолетний" if age >= 18 else "несовершеннолетний"
    print(f"\n  тернарный: {status}")

    # Вложенный тернарный (осторожно с читаемостью!):
    score = 75
    grade = "A" if score >= 90 else "B" if score >= 80 else "C"
    print(f"  вложенный тернарный: grade={grade}")

    # ---------- match / case (Python 3.10+) ----------
    # Аналог switch/case, но гораздо мощнее: с паттернами.
    def describe(value) -> str:
        match value:
            case 0:
                return "ноль"
            case 1 | 2 | 3:
                return "маленькое число"
            case int(n) if n < 0:
                return f"отрицательное {n}"
            case str(s) if len(s) == 0:
                return "пустая строка"
            case str(s):
                return f"строка '{s}'"
            case [x, y]:
                return f"список из двух: {x}, {y}"
            case {"key": v}:
                return f"dict с ключом 'key'={v}"
            case _:
                return f"что-то ещё: {value!r}"

    print("\n  match/case:")
    for v in [0, 2, -5, "", "hi", [1, 2], {"key": "val"}, None]:
        print(f"    {v!r} → {describe(v)}")


# =====================================================================
# 11. ЦИКЛЫ
# =====================================================================
def section_11_loops() -> None:
    """
    Циклы: for (по итератору), while (по условию),
    break, continue, else.
    """
    print("\n" + "=" * 60)
    print("11. ЦИКЛЫ")
    print("=" * 60)

    # ---------- for ----------
    # Итерирует по ЛЮБОМУ итерируемому: list, tuple, str, dict, range,
    # set, файл, генератор.
    print("  for по списку:")
    for item in [1, 2, 3]:
        print(f"    {item}")

    # range(stop) — 0..stop-1.
    # range(start, stop) — start..stop-1.
    # range(start, stop, step) — с шагом.
    print("\n  for i in range(5):")
    for i in range(5):
        print(f"    {i}")

    print("\n  range(2, 10, 2):")
    for i in range(2, 10, 2):
        print(f"    {i}")

    # Обратный диапазон:
    for i in range(3, 0, -1):
        print(f"    {i}")

    # ---------- enumerate ----------
    # enumerate(iterable, start=0) — пары (индекс, элемент).
    # Классика: не писать «i = 0; i += 1».
    print("\n  enumerate:")
    for i, word in enumerate(["apple", "banana", "cherry"], start=1):
        print(f"    {i}. {word}")

    # ---------- zip ----------
    # zip(*iterables) — идёт параллельно по нескольким итераторам.
    # Останавливается на САМОМ КОРОТКОМ.
    print("\n  zip:")
    names = ["Иван", "Мария", "Пётр"]
    ages = [30, 25, 40]
    for name, age in zip(names, ages):
        print(f"    {name}: {age}")

    # zip с распаковкой в dict:
    pairs = dict(zip(names, ages))
    print(f"  dict(zip(names, ages)) = {pairs}")

    # ---------- Итерация по словарю ----------
    d = {"a": 1, "b": 2, "c": 3}
    print("\n  итерация по dict:")
    for key in d:                       # по ключам (по умолчанию)
        print(f"    ключ: {key}")
    for key, value in d.items():        # по парам
        print(f"    {key} → {value}")

    # ---------- while ----------
    # Цикл по условию. Выполняется, пока условие истинно.
    print("\n  while:")
    n = 5
    while n > 0:
        print(f"    n={n}")
        n -= 1

    # Классика: бесконечный цикл с выходом по break.
    # while True:
    #     ...
    #     if условие:
    #         break

    # ---------- break и continue ----------
    # break — выйти из цикла НЕМЕДЛЕННО.
    # continue — пропустить оставшуюся часть итерации, перейти к следующей.
    print("\n  break:")
    for i in range(10):
        if i == 5:
            break
        print(f"    {i}")

    print("\n  continue (пропустить чётные):")
    for i in range(10):
        if i % 2 == 0:
            continue
        print(f"    {i}")

    # ---------- else на циклах ----------
    # ВАЖНО: блок else выполняется, если цикл завершился НОРМАЛЬНО
    # (без break). Это не «иначе» в обычном смысле!
    print("\n  for-else (без break):")
    for i in range(3):
        print(f"    {i}")
    else:
        print("    else: цикл завершился без break")

    print("\n  for-else (с break):")
    for i in range(10):
        if i == 2:
            break
        print(f"    {i}")
    else:
        print("    else НЕ выполнится — был break")

    # Практический пример: поиск элемента.
    items = [1, 2, 3, 4, 5]
    target = 3
    for item in items:
        if item == target:
            print(f"\n  найдено {target}")
            break
    else:
        print(f"  {target} не найдено")

    # ---------- Вложенные циклы ----------
    print("\n  вложенные циклы:")
    for i in range(1, 4):
        for j in range(1, 4):
            print(f"    {i}*{j}={i*j}", end=" ")
        print()   # перевод строки после внутреннего цикла

    # ---------- ВАЖНО: не изменяйте список во время итерации ----------
    # Классическая ошибка:
    nums = [1, 2, 3, 4, 5]
    # Плохо:
    for n in nums:
        if n % 2 == 0:
            nums.remove(n)   # пропустит элементы!
    print(f"\n  после плохого удаления: {nums}")
    # Хорошо: итерируйте по копии.
    nums = [1, 2, 3, 4, 5]
    for n in nums[:]:   # копия
        if n % 2 == 0:
            nums.remove(n)
    print(f"  после правильного: {nums}")


# =====================================================================
# 12. COMPREHENSION
# =====================================================================
def section_12_comprehensions() -> None:
    """
    Comprehensions — компактный способ создания коллекций из итераторов.

    Виды:
      [выражение for x in итер if условие]           — list
      {выражение for x in итер if условие}           — set
      {ключ: значение for x in итер if условие}      — dict
      (выражение for x in итер if условие)           — generator

    Читаются «снаружи внутрь»: сначала for, потом if,
    потом выражение-результат.
    """
    print("\n" + "=" * 60)
    print("12. COMPREHENSION")
    print("=" * 60)

    # ---------- List comprehension ----------
    # Квадраты чисел 0..4.
    squares = [x ** 2 for x in range(5)]
    print(f"  [x**2 for x in range(5)] = {squares}")

    # С условием:
    evens = [x for x in range(10) if x % 2 == 0]
    print(f"  чётные 0..9: {evens}")

    # Двойное условие:
    div_by_6 = [x for x in range(30) if x % 2 == 0 and x % 3 == 0]
    print(f"  делятся на 6: {div_by_6}")

    # Преобразование элементов:
    words = ["hello", "world"]
    upper = [w.upper() for w in words]
    print(f"  .upper(): {upper}")

    # Вложенные for (декартово произведение):
    pairs = [(i, j) for i in range(3) for j in range(2)]
    print(f"  вложенные for: {pairs}")

    # Эквивалентный цикл (для понимания):
    # result = []
    # for i in range(3):
    #     for j in range(2):
    #         result.append((i, j))

    # ---------- Dict comprehension ----------
    # {key_expr: value_expr for ...}
    squares_dict = {x: x ** 2 for x in range(5)}
    print(f"\n  dict comprehension: {squares_dict}")

    # Инверсия словаря:
    original = {"a": 1, "b": 2, "c": 3}
    inverted = {v: k for k, v in original.items()}
    print(f"  инверсия: {inverted}")

    # С фильтром:
    filtered = {k: v for k, v in original.items() if v > 1}
    print(f"  фильтр: {filtered}")

    # ---------- Set comprehension ----------
    # {expr for ...}
    unique_lengths = {len(w) for w in ["apple", "fig", "banana", "kiwi"]}
    print(f"\n  set comprehension: {unique_lengths}")

    # ---------- Generator expression ----------
    # (expr for ...) — ленивый генератор, НЕ создаёт список сразу.
    # Экономит память на больших данных.
    gen = (x ** 2 for x in range(5))
    print(f"\n  generator: {gen}")
    print(f"  list(gen): {list(gen)}")
    # ВАЖНО: генератор ОДНОРАЗОВЫЙ. После прохода — исчерпан.

    # Генератор в функцию — без промежуточного списка:
    total = sum(x ** 2 for x in range(1000))
    print(f"  sum(x**2 for x in range(1000)) = {total}")

    # ---------- Вложенные comprehension ----------
    # Список списков:
    matrix = [[i * j for j in range(3)] for i in range(3)]
    print(f"\n  матрица: {matrix}")

    # Разворачивание (flatten):
    flat = [x for row in matrix for x in row]
    print(f"  flatten: {flat}")

    # ---------- Условие ПОСЛЕ выражения (if-else) ----------
    # Отличается от фильтра: должно быть ОБЕ ветки!
    # [a if cond else b for x in iterable]
    # Нет ключевого слова if ПОСЛЕ for — фильтра нет,
    # просто выбирается одно из двух значений.
    signs = ["+" if x >= 0 else "-" for x in [1, -2, 3, -4]]
    print(f"\n  if-else в выражении: {signs}")


# =====================================================================
# 13. ФУНКЦИИ
# =====================================================================
def section_13_functions() -> None:
    """
    Функции — основной способ организации кода.
    """
    print("\n" + "=" * 60)
    print("13. ФУНКЦИИ")
    print("=" * 60)

    # ---------- Простая функция ----------
    def greet(name: str) -> str:
        """Вернуть приветствие.

        Args:
            name: имя человека.

        Returns:
            строка приветствия.
        """
        return f"Hello, {name}!"

    print(f"\n  greet('Иван') = {greet('Иван')!r}")

    # Docstring доступен через __doc__.
    print(f"  greet.__doc__ = {greet.__doc__[:40]!r}...")

    # ---------- Без return → возвращает None ----------
    def log(msg: str) -> None:
        """Просто печатает."""
        print(f"    [log] {msg}")

    result = log("hi")
    print(f"\n  log('hi') вернул: {result}")

    # ---------- Несколько значений через кортеж ----------
    def min_max(nums: list) -> tuple:
        """Вернуть минимум и максимум списка."""
        return min(nums), max(nums)

    lo, hi = min_max([3, 1, 4, 1, 5])
    print(f"\n  min_max: lo={lo}, hi={hi}")

    # ---------- Параметры ----------
    # 1) Позиционные и keyword-аргументы:
    def create_user(name, age, city="Москва"):
        return {"name": name, "age": age, "city": city}

    print(f"\n  positional: {create_user('Иван', 30)}")
    print(f"  keyword:    {create_user(age=30, name='Иван')}")
    print(f"  default:    {create_user('Иван', 30, city='СПб')}")

    # 2) *args — произвольное число позиционных аргументов.
    # Внутри — кортеж.
    def sum_all(*args):
        """Сумма всех переданных аргументов."""
        return sum(args)

    print(f"\n  sum_all(1,2,3) = {sum_all(1, 2, 3)}")
    print(f"  sum_all()      = {sum_all()}")

    # 3) **kwargs — произвольное число именованных аргументов.
    # Внутри — dict.
    def show_kwargs(**kwargs):
        return kwargs

    print(f"  show_kwargs(a=1, b=2) = {show_kwargs(a=1, b=2)}")

    # 4) Комбинация: обычные + *args + **kwargs.
    def mixed(first, *args, **kwargs):
        return f"first={first}, args={args}, kwargs={kwargs}"

    print(f"  mixed(1, 2, 3, x=4) = {mixed(1, 2, 3, x=4)}")

    # 5) Keyword-only аргументы: после * (или *args).
    # Их можно передать ТОЛЬКО по имени.
    def kw_only(a, *, b, c=10):
        return a, b, c

    print(f"\n  kw_only(1, b=2)     = {kw_only(1, b=2)}")
    # kw_only(1, 2) — TypeError: b keyword-only!

    # 6) Positional-only аргументы: до / (Python 3.8+).
    # Их можно передать ТОЛЬКО позиционно.
    def pos_only(a, b, /, c=3):
        return a, b, c

    print(f"  pos_only(1, 2)      = {pos_only(1, 2)}")
    print(f"  pos_only(1, 2, c=4) = {pos_only(1, 2, c=4)}")
    # pos_only(a=1, b=2) — TypeError!

    # ---------- Изменяемые default-аргументы — ЛОВУШКА! ----------
    # ПЛОХО: default создаётся ОДИН РАЗ при объявлении функции!
    def bad_append(item, lst=[]):
        lst.append(item)
        return lst

    print(f"\n  ЛОВУШКА bad_append:")
    print(f"    bad_append(1) = {bad_append(1)}")
    print(f"    bad_append(2) = {bad_append(2)}  ← тот же список!")
    print(f"    bad_append(3) = {bad_append(3)}")

    # ПРАВИЛЬНО: использовать None как «нет значения».
    def good_append(item, lst=None):
        if lst is None:
            lst = []
        lst.append(item)
        return lst

    print(f"  ПРАВИЛЬНО good_append:")
    print(f"    good_append(1) = {good_append(1)}")
    print(f"    good_append(2) = {good_append(2)}  ← новый список")

    # ---------- Lambda ----------
    # Анонимная функция «одно выражение».
    # Синтаксис: lambda args: expression
    # НЕ может содержать statements (if/for/while — только выражения).
    square = lambda x: x ** 2
    print(f"\n  lambda x: x**2 → square(5) = {square(5)}")

    # Чаще используется как key или короткий callback:
    nums = [(3, "c"), (1, "a"), (2, "b")]
    sorted_nums = sorted(nums, key=lambda p: p[0])
    print(f"  sorted по lambda: {sorted_nums}")

    # Условное выражение в lambda работает (это выражение!):
    sign = lambda x: 1 if x > 0 else -1 if x < 0 else 0
    print(f"  lambda с if-else: sign(-5)={sign(-5)}, sign(0)={sign(0)}")

    # ---------- Замыкания (closures) ----------
    # Функция может «захватить» переменные из окружающей области.
    def make_counter():
        count = 0

        def increment():
            nonlocal count      # ← объявляем, что меняем внешнюю переменную
            count += 1
            return count

        return increment

    counter = make_counter()
    print(f"\n  замыкание-счётчик:")
    print(f"    counter() = {counter()}")
    print(f"    counter() = {counter()}")
    print(f"    counter() = {counter()}")

    # ---------- Декораторы ----------
    # Декоратор — функция, которая «оборачивает» другую функцию,
    # добавляя поведение без изменения её кода.
    # Синтаксис: @decorator перед def.
    import time as _time
    from functools import wraps

    def timing(func):
        """Декоратор: замеряет время выполнения."""
        @wraps(func)    # сохраняет __name__ и __doc__ обёрнутой функции
        def wrapper(*args, **kwargs):
            t0 = _time.perf_counter()
            result = func(*args, **kwargs)
            elapsed = _time.perf_counter() - t0
            print(f"    [timing] {func.__name__} заняла {elapsed:.6f} сек")
            return result
        return wrapper

    @timing
    def slow_sum(n):
        """Сумма 0..n-1."""
        return sum(range(n))

    print(f"\n  декоратор @timing:")
    result = slow_sum(100_000)
    print(f"  результат: {result}")

    # Декоратор с аргументами:
    def repeat(times):
        """Повторить вызов функции N раз."""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                for _ in range(times):
                    result = func(*args, **kwargs)
                return result
            return wrapper
        return decorator

    @repeat(3)
    def say_hi():
        print("    hi")

    print("\n  @repeat(3):")
    say_hi()

    # ---------- Рекурсия ----------
    def factorial(n: int) -> int:
        """Факториал через рекурсию."""
        if n <= 1:
            return 1
        return n * factorial(n - 1)

    print(f"\n  factorial(5) = {factorial(5)}")

    # ---------- Аннотации типов (type hints) ----------
    # Не проверяются в рантайме, но помогают IDE и читателям.
    # Синтаксис: param: type, return: type.
    def add_typed(a: int, b: int) -> int:
        return a + b

    print(f"\n  add_typed(2, 3) = {add_typed(2, 3)}")
    # Аннотации хранятся в __annotations__:
    print(f"  __annotations__ = {add_typed.__annotations__}")

    # Более сложные аннотации:
    from typing import Optional, Union, List, Dict

    def find_user(user_id: int) -> Optional[dict]:
        """Optional[X] = X или None."""
        return None

    def process(items: list[int]) -> dict[str, int]:
        """list[int] — список int (3.9+). dict[str, int] — dict str→int."""
        return {str(i): i for i in items}

    print(f"  process([1, 2, 3]) = {process([1, 2, 3])}")

    # ---------- Функции — объекты первого класса ----------
    # Их можно присваивать, передавать, возвращать.
    def say_hello():
        return "hello"

    def say_bye():
        return "bye"

    funcs = [say_hello, say_bye]
    for f in funcs:
        print(f"  вызов {f.__name__} → {f()!r}")

    # ---------- Встроенные функции высшего порядка ----------
    # map(func, iterable) — применить func к каждому элементу.
    print(f"\n  map(str, [1,2,3]) = {list(map(str, [1, 2, 3]))}")
    # filter(func, iterable) — оставить, где func истинна.
    print(f"  filter(even, [1..5]) = {list(filter(lambda x: x % 2 == 0, range(1, 6)))}")
    # reduce — свернуть (в functools).
    # any(iterable) — True, если хоть один истинен.
    print(f"  any([0, False, 1]) = {any([0, False, 1])}")
    # all(iterable) — True, если ВСЕ истинны.
    print(f"  all([1, True, 2]) = {all([1, True, 2])}")


# =====================================================================
# 14. ИСКЛЮЧЕНИЯ
# =====================================================================
def section_14_exceptions() -> None:
    """
    Исключения — механизм обработки ошибок.
    """
    print("\n" + "=" * 60)
    print("14. ИСКЛЮЧЕНИЯ")
    print("=" * 60)

    # ---------- try / except ----------
    try:
        result = 10 / 0
    except ZeroDivisionError as exc:
        print(f"  ZeroDivisionError: {exc}")

    # ---------- Несколько типов исключений ----------
    def parse_int(s: str) -> int:
        try:
            return int(s)
        except ValueError:
            print(f"  ValueError: не число {s!r}")
            return 0

    print(f"\n  parse_int('42') = {parse_int('42')}")
    print(f"  parse_int('abc') = {parse_int('abc')}")

    # Кортеж типов в одном except:
    try:
        int("abc")
    except (ValueError, TypeError) as exc:
        print(f"  (ValueError, TypeError): {exc}")

    # ---------- else и finally ----------
    # else: выполняется, если в try НЕ было исключения.
    # finally: выполняется ВСЕГДА (и при ошибке, и без).
    def safe_divide(a, b):
        try:
            result = a / b
        except ZeroDivisionError:
            print("  деление на ноль")
            return None
        else:
            print(f"  успех: {result}")
            return result
        finally:
            print("  finally: освобождаем ресурсы")

    print("\n  safe_divide(10, 2):")
    safe_divide(10, 2)
    print("\n  safe_divide(10, 0):")
    safe_divide(10, 0)

    # ---------- raise — выбросить исключение ----------
    def validate_age(age: int) -> None:
        if age < 0:
            raise ValueError(f"Возраст не может быть отрицательным: {age}")
        if age > 150:
            raise ValueError(f"Слишком большой возраст: {age}")

    print("\n  validate_age(-5):")
    try:
        validate_age(-5)
    except ValueError as exc:
        print(f"    {exc}")

    # ---------- Иерархия исключений ----------
    # Все исключения — наследники Exception.
    # Стандартные:
    #   Exception
    #     ├── ArithmeticError
    #     │     └── ZeroDivisionError
    #     ├── LookupError
    #     │     ├── IndexError   (индекс вне диапазона)
    #     │     └── KeyError     (нет ключа в dict)
    #     ├── ValueError         (неверное значение)
    #     ├── TypeError          (неверный тип)
    #     ├── AttributeError     (нет атрибута)
    #     ├── NameError          (неизвестное имя)
    #     ├── OSError
    #     │     └── FileNotFoundError
    #     └── RuntimeError
    #           └── RecursionError

    # ---------- Порядок except ----------
    # От частного к общему — иначе частное никогда не сработает.
    try:
        raise ValueError("моё исключение")
    except ValueError as exc:
        print(f"\n  частное: {exc}")
    except Exception as exc:
        print(f"  общее: {exc}")

    # ---------- Своё исключение ----------
    # Наследуемся от Exception. (Тут без ООП-подробностей —
    # просто синтаксис.)
    class MyError(Exception):
        pass

    try:
        raise MyError("что-то не так")
    except MyError as exc:
        print(f"\n  MyError: {exc}")

    # ---------- assert ----------
    # Утверждение: если условие ложно — AssertionError.
    # Используется для внутренних проверок (в тестах, отладке).
    # ВАЖНО: assert можно отключить флагом -O, не полагайтесь на него
    # для критической валидации!
    x = 5
    assert x > 0, "x должен быть положительным"
    print("\n  assert x > 0 прошёл")

    try:
        assert x < 0, "x должен быть отрицательным"
    except AssertionError as exc:
        print(f"  AssertionError: {exc}")

    # ---------- Полезные приёмы ----------
    # 1) Не глотайте исключения молча:
    #    except: pass — ПЛОХО, ошибки исчезают!
    # 2) Ловите конкретные исключения, не всё подряд.
    # 3) Используйте finally для освобождения ресурсов
    #    (или with — см. след. раздел).
    # 4) Не используйте исключения для обычного потока управления.


# =====================================================================
# 15. КОНТЕКСТНЫЕ МЕНЕДЖЕРЫ (WITH)
# =====================================================================
def section_15_with() -> None:
    """
    with — гарантирует выполнение cleanup-кода
    (закрытие файла, освобождение ресурсов) даже при ошибке.

    Протокол: объект должен иметь __enter__ и __exit__.
    """
    print("\n" + "=" * 60)
    print("15. КОНТЕКСТНЫЕ МЕНЕДЖЕРЫ (WITH)")
    print("=" * 60)

    # ---------- Стандартное использование: файлы ----------
    # with open(...) as f: — файл автоматически закроется,
    # даже если внутри блока произошло исключение.
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "demo.txt"
        with open(path, "w", encoding="utf-8") as f:
            f.write("hello")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        print(f"  with open: {content!r}")

    # ---------- Несколько контекстов в одном with ----------
    with tempfile.TemporaryDirectory() as tmp:
        p1 = Path(tmp) / "a.txt"
        p2 = Path(tmp) / "b.txt"
        with open(p1, "w") as f1, open(p2, "w") as f2:
            f1.write("a")
            f2.write("b")
        print("  несколько with-контекстов: ok")

    # ---------- Свой контекстный менеджер через contextlib ----------
    from contextlib import contextmanager

    @contextmanager
    def timer(label: str):
        """Замеряет время выполнения блока."""
        import time as _t
        start = _t.perf_counter()
        try:
            yield   # в этой точке выполняется код из блока with
        finally:
            elapsed = _t.perf_counter() - start
            print(f"  [{label}] {elapsed:.6f} сек")

    with timer("сумма"):
        total = sum(range(1_000_000))
    print(f"  total = {total}")


# =====================================================================
# 16. ИТЕРАТОРЫ И ГЕНЕРАТОРЫ
# =====================================================================
def section_16_iterators() -> None:
    """
    Итераторы — объекты с методом __next__().
    Генераторы — функции с yield, возвращающие итераторы.
    """
    print("\n" + "=" * 60)
    print("16. ИТЕРАТОРЫ И ГЕНЕРАТОРЫ")
    print("=" * 60)

    # ---------- Итератор из итерируемого ----------
    # iter(obj) — получить итератор.
    # next(it) — следующий элемент или StopIteration.
    lst = [1, 2, 3]
    it = iter(lst)
    print(f"  next(it) = {next(it)}")
    print(f"  next(it) = {next(it)}")
    print(f"  next(it) = {next(it)}")
    # next(it) снова → StopIteration

    # next(it, default) — вернуть default вместо исключения.
    print(f"  next(it, '—') = {next(it, '—')!r}")

    # ---------- for-цикл работает через iter/next ----------
    # Это эквивалент:
    #   it = iter(iterable)
    #   while True:
    #       try:
    #           x = next(it)
    #       except StopIteration:
    #           break
    #       ... обработка x ...

    # ---------- Генератор: функция с yield ----------
    # yield «приостанавливает» функцию, сохраняя состояние.
    # При следующем вызове next() — продолжится с этой точки.
    def countdown(n: int):
        """Генератор: n, n-1, ..., 1."""
        print(f"    [старт countdown({n})]")
        while n > 0:
            yield n
            n -= 1
        print("    [конец countdown]")

    print("\n  генератор countdown:")
    gen = countdown(3)
    print(f"    next(gen) = {next(gen)}")
    print(f"    next(gen) = {next(gen)}")
    print(f"    next(gen) = {next(gen)}")
    # next(gen) → StopIteration

    # В for-цикле:
    print("    for x in countdown(3):")
    for x in countdown(3):
        print(f"      {x}")

    # ---------- Генератор бесконечный ----------
    # Генератор может быть бесконечным — значения по требованию.
    def infinite_counter(start=0):
        while True:
            yield start
            start += 1

    # Внимание: не list(infinite_counter())! — бесконечный цикл.
    # Берём первые 5 через ограничение в for:
    print("\n  бесконечный генератор (первые 5):")
    gen = infinite_counter()
    for _ in range(5):
        print(f"    {next(gen)}")

    # ---------- send() — двусторонний обмен ----------
    # В генератор можно «послать» значение через .send(value).
    # Оно становится результатом yield.
    def echo_generator():
        print("    [echo: готов]")
        while True:
            received = yield   # ждём значение
            print(f"    [echo: получил {received!r}]")

    print("\n  send():")
    gen = echo_generator()
    next(gen)            # «разогреть» генератор до первого yield
    gen.send("hello")
    gen.send("world")

    # ---------- yield from ----------
    # Делегирует итерацию другому итерируемому.
    def chain_generators():
        yield from [1, 2]
        yield from (3, 4)
        yield from "ab"

    print(f"\n  yield from: {list(chain_generators())}")

    # ---------- Генераторные выражения ----------
    # Компактный синтаксис генератора:
    gen = (x * x for x in range(5))
    print(f"\n  (x*x for x in range(5)) = {gen}")
    print(f"  list(gen) = {list(gen)}")

    # ---------- Ленивость: экономия памяти ----------
    # Генератор не хранит все значения — только текущее состояние.
    # Пример: сумма квадратов до 10^6 без списка.
    total = sum(x * x for x in range(1_000_000))
    print(f"\n  sum(x*x for x in range(10^6)) = {total}")


# =====================================================================
# 17. СРЕЗЫ И РАСПАКОВКА
# =====================================================================
def section_17_slicing_unpacking() -> None:
    """
    Срезы работают для всех последовательностей (str, list, tuple, range).
    """
    print("\n" + "=" * 60)
    print("17. СРЕЗЫ И РАСПАКОВКА")
    print("=" * 60)

    # ---------- Срезы ----------
    # seq[start:stop:step]
    s = "abcdefghij"
    lst = list(range(10))

    print(f"  s = {s!r}")
    print(f"  s[2:5]   = {s[2:5]!r}")     # cde
    print(f"  s[:3]    = {s[:3]!r}")      # abc
    print(f"  s[7:]    = {s[7:]!r}")      # hij
    print(f"  s[::2]   = {s[::2]!r}")     # acegi
    print(f"  s[1::2]  = {s[1::2]!r}")    # bdfhj
    print(f"  s[::-1]  = {s[::-1]!r}")    # разворот
    print(f"  s[-3:]   = {s[-3:]!r}")     # hij (последние 3)
    print(f"  s[:-3]   = {s[:-3]!r}")     # abcdefg

    print(f"\n  lst = {lst}")
    print(f"  lst[2:5] = {lst[2:5]}")
    print(f"  lst[::-1] = {lst[::-1]}")

    # Присваивание в срез (только для list!):
    lst2 = [1, 2, 3, 4, 5]
    lst2[1:4] = [20, 30]         # заменили 3 элемента на 2
    print(f"\n  lst2[1:4]=[20,30]: {lst2}")

    # Удаление через срез:
    lst3 = [1, 2, 3, 4, 5]
    del lst3[1:4]
    print(f"  del lst3[1:4]: {lst3}")

    # ---------- Распаковка ----------
    # Кортеж/список слева — имена, справа — итерируемое.
    a, b, c = [1, 2, 3]
    print(f"\n  a,b,c = [1,2,3] → {a}, {b}, {c}")

    # Со звёздочкой:
    first, *rest = [1, 2, 3, 4, 5]
    print(f"  first, *rest = {first}, {rest}")

    *init, last = [1, 2, 3, 4, 5]
    print(f"  *init, last = {init}, {last}")

    first, *middle, last = [1, 2, 3, 4, 5]
    print(f"  first, *middle, last = {first}, {middle}, {last}")

    # Вложенная распаковка:
    (a, b), c = (1, 2), 3
    print(f"  (a,b), c = (1,2), 3 → a={a}, b={b}, c={c}")

    # Из строки:
    x, y, z = "abc"
    print(f"  x,y,z = 'abc' → {x}, {y}, {z}")

    # ---------- Распаковка в аргументы ----------
    # *iterable — распаковать в позиционные аргументы.
    # **dict — распаковать в keyword-аргументы.
    def f(a, b, c=3):
        return a, b, c

    args = [1, 2, 3]
    print(f"\n  f(*[1,2,3]) = {f(*args)}")
    kwargs = {"a": 1, "b": 2, "c": 99}
    print(f"  f(**{{'a':1,'b':2,'c':99}}) = {f(**kwargs)}")


# =====================================================================
# 18. ВСТРОЕННЫЕ ФУНКЦИИ: ОБЗОР
# =====================================================================
def section_18_builtins() -> None:
    """
    Ключевые встроенные функции.
    """
    print("\n" + "=" * 60)
    print("18. ВСТРОЕННЫЕ ФУНКЦИИ: ОБЗОР")
    print("=" * 60)

    # ---------- Длина и агрегаты ----------
    nums = [3, 1, 4, 1, 5, 9, 2, 6]
    print(f"  len(nums) = {len(nums)}")
    print(f"  sum(nums) = {sum(nums)}")
    print(f"  min(nums) = {min(nums)}")
    print(f"  max(nums) = {max(nums)}")

    # С key:
    words = ["apple", "fig", "banana"]
    print(f"  min по длине: {min(words, key=len)!r}")
    print(f"  max по длине: {max(words, key=len)!r}")

    # ---------- Сортировка ----------
    print(f"\n  sorted([3,1,2]) = {sorted([3, 1, 2])}")
    print(f"  sorted(reverse=True) = {sorted([3, 1, 2], reverse=True)}")
    print(f"  sorted(words, key=len) = {sorted(words, key=len)}")
    print(f"  sorted(words, key=str.lower) = {sorted(words, key=str.lower)}")

    # ---------- reversed ----------
    print(f"\n  list(reversed([1,2,3])) = {list(reversed([1, 2, 3]))}")

    # ---------- range ----------
    print(f"\n  range(5): {list(range(5))}")
    print(f"  range(2, 8, 2): {list(range(2, 8, 2))}")

    # ---------- any / all ----------
    print(f"\n  any([0, '', 1]) = {any([0, '', 1])}")
    print(f"  all([1, 2, 3])  = {all([1, 2, 3])}")
    print(f"  all([1, 0, 3])  = {all([1, 0, 3])}")

    # ---------- type / isinstance / id ----------
    print(f"\n  type(42) = {type(42)}")
    print(f"  isinstance(42, int) = {isinstance(42, int)}")

    # ---------- Преобразования ----------
    print(f"\n  int('42') = {int('42')}")
    print(f"  float('3.14') = {float('3.14')}")
    print(f"  str(42) = {str(42)!r}")
    print(f"  bool(1) = {bool(1)}")
    print(f"  list('abc') = {list('abc')}")
    print(f"  tuple([1,2]) = {tuple([1, 2])}")
    print(f"  set([1,1,2]) = {set([1, 1, 2])}")
    print(f"  dict([('a',1)]) = {dict([('a', 1)])}")

    # ---------- map / filter / zip / enumerate / reversed ----------
    print(f"\n  list(map(str, [1,2,3])) = {list(map(str, [1, 2, 3]))}")
    print(f"  list(filter(lambda x: x>1, [1,2,3])) = {list(filter(lambda x: x > 1, [1, 2, 3]))}")
    print(f"  list(zip('ab', 'xy')) = {list(zip('ab', 'xy'))}")
    print(f"  list(enumerate('ab')) = {list(enumerate('ab'))}")

    # ---------- Проверки ----------
    print(f"\n  isinstance('hi', str) = {isinstance('hi', str)}")
    print(f"  callable(len) = {callable(len)}")
    print(f"  hasattr('hi', 'upper') = {hasattr('hi', 'upper')}")

    # ---------- Ввод/вывод и система ----------
    # print(), input(), open(), help(), dir()
    # dir(obj) — список атрибутов объекта.
    print(f"\n  dir([]) первые 5: {dir([])[:5]}")


# =====================================================================
# 19. ОБЛАСТЬ ВИДИМОСТИ (LOCAL/GLOBAL/NONLOCAL)
# =====================================================================
def section_19_scope() -> None:
    """
    Область видимости: где переменная доступна.

    LEGB: Local → Enclosing → Global → Built-in.
    Поиск имени идёт снаружи внутрь:
      1. Локальная (в функции).
      2. Объемлющая (внешняя функция, если есть).
      3. Глобальная (на уровне модуля).
      4. Встроенная (builtins).
    """
    print("\n" + "=" * 60)
    print("19. ОБЛАСТЬ ВИДИМОСТИ")
    print("=" * 60)

    # ---------- Глобальная переменная ----------
    global_var = "я глобальная"

    def read_global():
        # Чтение глобальной — работает без объявлений.
        return global_var

    print(f"\n  read_global() = {read_global()!r}")

    def modify_global():
        # Без global внутри функции создаётся ЛОКАЛЬНАЯ переменная
        # с тем же именем — глобальная не меняется!
        global_var = "локальная"
        return global_var

    print(f"  modify_global() = {modify_global()!r}")
    print(f"  global_var = {global_var!r}  (не изменилась!)")

    def modify_global_correct():
        global global_var   # ← объявляем, что работаем с глобальной
        global_var = "изменённая глобальная"

    modify_global_correct()
    print(f"  после global: global_var = {global_var!r}")

    # ---------- nonlocal ----------
    # Для изменения переменной во ВНЕШНЕЙ функции (не глобальной).
    def outer():
        x = 10

        def inner():
            nonlocal x   # ← работаем с x из outer
            x = 20

        inner()
        return x

    print(f"\n  outer() с nonlocal = {outer()}  (было 10, стало 20)")

    # ---------- Локальные переменные ----------
    def local_demo():
        local_x = "я локальная"
        return local_x

    print(f"\n  local_demo() = {local_demo()!r}")
    # Снаружи local_x недоступна.

    # ---------- Изменяемые объекты в замыканиях ----------
    # ВАЖНО: если объект изменяемый (list, dict), его можно
    # мутировать БЕЗ nonlocal/global.
    outer_list = []

    def append_item(item):
        outer_list.append(item)   # НЕ присваивание — мутация!

    append_item("a")
    append_item("b")
    print(f"\n  мутация внешнего списка: {outer_list}")

    # ---------- Практический совет ----------
    # Старайтесь НЕ использовать global: передавайте аргументы
    # и возвращайте результат. Это делает код предсказуемым.


# =====================================================================
# 20. ВВОД/ВЫВОД (INPUT, PRINT)
# =====================================================================
def section_20_io() -> None:
    """
    input() и print() — базовый ввод/вывод.
    """
    print("\n" + "=" * 60)
    print("20. ВВОД/ВЫВОД (INPUT, PRINT)")
    print("=" * 60)

    # ---------- print ----------
    # print(*objects, sep=' ', end='\n', file=sys.stdout, flush=False)
    #
    # *objects — одно или несколько значений.
    # sep      — разделитель между ними (по умолчанию ' ').
    # end      — что печатать в конце (по умолчанию '\n').
    # file     — куда печатать (по умолчанию sys.stdout).
    # flush    — сбросить буфер (важно для прогресс-бара).

    print("  --- print ---")
    print("a", "b", "c")                       # a b c
    print("a", "b", "c", sep="-")              # a-b-c
    print("строка 1", end=" ")                 # без \n
    print("строка 2")                          # продолжает первую

    # Вывод в stderr (диагностика):
    print("  сообщение в stderr", file=sys.stderr)

    # ---------- input ----------
    # input(prompt='') — запросить строку у пользователя.
    # ВСЕГДА возвращает строку. Для чисел — int(input()) или float().
    #
    # В демо НЕ вызываем, чтобы не блокироваться.
    # Пример (закомментирован):
    #   name = input("Как вас зовут? ")
    #   age = int(input("Ваш возраст: "))
    #   print(f"Привет, {name}! Тебе {age} лет.")
    print("\n  --- input ---")
    print("  input('prompt> ') — запросить строку (возвращает str)")
    print("  для числа: int(input('возраст: '))")
    print("  В демо НЕ вызывается, чтобы не блокироваться.")

    # ---------- f-строки для форматирования вывода ----------
    name = "Иван"
    age = 30
    print(f"\n  f-строка: {name} — {age} лет")

    # ---------- Многострочный вывод ----------
    # Тройные кавычки:
    text = """Строка 1
Строка 2
Строка 3"""
    print(f"\n  многострочная: {text!r}")

    # Или через несколько print с end="\n":
    for i in range(3):
        print(f"  строка {i + 1}")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """
    Прогоняет все разделы подряд.
    """
    print("=" * 60)
    print("СИНТАКСИС PYTHON — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    section_01_variables()
    section_02_numbers()
    section_03_strings()
    section_04_bool_none()
    section_05_lists()
    section_06_tuples()
    section_07_sets()
    section_08_dicts()
    section_09_operators()
    section_10_conditions()
    section_11_loops()
    section_12_comprehensions()
    section_13_functions()
    section_14_exceptions()
    section_15_with()
    section_16_iterators()
    section_17_slicing_unpacking()
    section_18_builtins()
    section_19_scope()
    section_20_io()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
