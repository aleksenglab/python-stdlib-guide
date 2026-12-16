# -*- coding: utf-8 -*-
"""
====================================================================
СТРУКТУРЫ ДАННЫХ И ИТЕРАТОРЫ В PYTHON — ПОДРОБНЫЙ РАЗБОР
====================================================================

Пять ключевых модулей стандартной библиотеки:

  1. collections  — специализированные контейнеры
                    (namedtuple, deque, Counter, defaultdict,
                     OrderedDict, ChainMap)
  2. itertools    — ленивые итераторы и «iterator algebra»
                    (бесконечные, завершающиеся, комбинаторные)
  3. functools    — работа с функциями
                    (lru_cache, partial, reduce, wraps,
                     cmp_to_key, total_ordering)
  4. dataclasses  — классы данных без шаблонного кода
                    (@dataclass, field, default_factory,
                     __post_init__, frozen, order)
  5. heapq        — очередь с приоритетом (min-куча)
                    (heapify, heappush, heappop, nsmallest,
                     nlargest, merge)

Для каждой функции: ЧТО делает, ЗАЧЕМ нужна, КОГДА применять.

Запуск:
    python containers_demo.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------

# collections — специализированные контейнеры.
# Дополняет встроенные dict/list/set/tuple.
from collections import (
    namedtuple,       # кортеж с именованными полями
    deque,            # двусторонняя очередь (O(1) на обоих концах)
    Counter,          # счётчик вхождений
    defaultdict,      # словарь с фабрикой значений по умолчанию
    OrderedDict,      # словарь с запоминанием порядка (нужен реже с 3.7)
    ChainMap,         # объединение нескольких словарей без копирования
)

# itertools — «iterator algebra»: строительные блоки для итераторов.
import itertools

# functools — высшие функции (принимают/возвращают функции).
from functools import (
    lru_cache,        # кеширование результатов функции
    cache,            # то же, что lru_cache(maxsize=None) (3.9+)
    partial,          # «заморозить» часть аргументов функции
    reduce,           # свернуть последовательность в одно значение
    wraps,            # сохранить метаданные при декорировании
    cmp_to_key,       # превратить функцию сравнения в key-функцию
    total_ordering,   # сгенерировать методы сравнения по __eq__ + одному
)

# dataclasses — классы данных с автогенерацией __init__/__repr__/__eq__.
from dataclasses import (
    dataclass,        # декоратор для класса данных
    field,            # настройка отдельного поля (default_factory и т.п.)
    asdict,           # dataclass -> dict
    astuple,          # dataclass -> tuple
    replace,          # создать новый экземпляр с заменёнными полями
)

# heapq — очередь с приоритетом на основе списка (min-куча).
import heapq

# operator — функции-аналоги операторов (add, mul, itemgetter, ...).
# Нужны там, где требуется ФУНКЦИЯ, а не оператор (map, reduce, sorted key).
import operator

# sys — нужен для сравнения размера list и array в демо.
import sys


# =====================================================================
# РАЗДЕЛ 1. COLLECTIONS
# =====================================================================

def demo_namedtuple() -> None:
    """
    namedtuple — фабрика классов-кортежей с именованными полями.

    ЗАЧЕМ:
      Обычный tuple требует помнить индексы (point[0], point[1]).
      namedtuple даёт доступ по имени (point.x, point.y), оставаясь
      лёгким и неизменяемым, как tuple.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - «Запись» с фиксированным набором полей: координаты,
        строки таблиц, результаты SQL-запросов.
      - Возврат нескольких значений из функции с понятными именами.
      - Лёгкие объекты-значения, когда полноценный класс избыточен.
    """
    print("\n--- namedtuple ---")

    # Создаём класс Point с полями x и y.
    # Второй аргумент — строка с именами полей через пробел
    # ИЛИ список/кортеж имён: ["x", "y"].
    Point = namedtuple("Point", "x y")

    # Создание экземпляра — как у обычного класса.
    p = Point(3, 4)
    print(f"  p = {p}")                        # Point(x=3, y=4)
    print(f"  p.x = {p.x}, p.y = {p.y}")        # доступ по имени

    # Доступ по индексу тоже работает — это же кортеж под капотом.
    print(f"  p[0] = {p[0]}, p[1] = {p[1]}")

    # Распаковка — как у обычного кортежа.
    x, y = p
    print(f"  распаковка: x={x}, y={y}")

    # _asdict() — превратить в dict (удобно для сериализации в JSON).
    print(f"  _asdict() = {p._asdict()}")

    # _replace() — создать НОВЫЙ экземпляр с изменённым полем.
    # ВАЖНО: исходный p НЕ изменяется (namedtuple неизменяем!).
    p2 = p._replace(x=10)
    print(f"  _replace(x=10) = {p2}")
    print(f"  p остался прежним: {p}")

    # _fields — кортеж имён полей. Полезно для интроспекции.
    print(f"  _fields = {Point._fields}")

    # ЛОВУШКА: p.x = 10 бросит AttributeError.
    # Для «изменения» используйте _replace().


def demo_deque() -> None:
    """
    deque — двусторонняя очередь (double-ended queue).

    ЗАЧЕМ:
      list хорош для операций в конце (append/pop — O(1)),
      но вставка/удаление в НАЧАЛЕ — O(n), потому что сдвигается
      весь массив. deque даёт O(1) на ОБОИХ концах.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Очереди (FIFO) и стеки (LIFO).
      - «Скользящее окно» при обработке потока.
      - Кольцевые буферы через maxlen.
      - Обход дерева/графа в ширину (BFS).
    """
    print("\n--- deque ---")

    dq = deque([1, 2, 3, 4, 5])
    print(f"  исходная: {dq}")

    # append / appendleft — добавить в конец / начало за O(1).
    dq.append(6)
    dq.appendleft(0)
    print(f"  append(6), appendleft(0): {dq}")

    # pop / popleft — извлечь с конца / начала за O(1).
    print(f"  pop()        = {dq.pop()}")
    print(f"  popleft()    = {dq.popleft()}")
    print(f"  после: {dq}")

    # rotate(n) — циклический сдвиг: n>0 вправо, n<0 влево.
    dq.rotate(2)
    print(f"  rotate(2)  = {dq}")
    dq.rotate(-1)
    print(f"  rotate(-1) = {dq}")

    # maxlen — ограничение размера. При переполнении «лишний»
    # элемент с противоположного конца вытесняется сам.
    # Классический приём для «последних N событий».
    recent = deque(maxlen=3)
    for i in range(5):
        recent.append(i)
    print(f"  deque(maxlen=3) после 0..4: {recent}")   # [2, 3, 4]

    # extend / extendleft — добавить несколько элементов.
    # ВНИМАНИЕ: extendleft добавляет в ОБРАТНОМ порядке!
    dq.extend([7, 8])
    print(f"  extend([7,8]): {dq}")
    dq.extendleft([9, 10])   # в начале окажутся 10, 9 (не 9, 10!)
    print(f"  extendleft([9,10]): {dq}")


def demo_counter() -> None:
    """
    Counter — словарь-счётчик: подсчитывает вхождения элементов.

    ЗАЧЕМ:
      Вместо ручного цикла с dict.get() — одна строка.
      Counter — подкласс dict, специально для подсчёта
      хешируемых объектов.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Частотный анализ: слова, символы, события.
      - Проверка анаграмм.
      - Топ-N самых частых элементов.
      - Мультимножества (Counter поддерживает +, -, &, |).
    """
    print("\n--- Counter ---")

    words = ["apple", "banana", "apple", "cherry", "banana", "apple"]
    c = Counter(words)
    print(f"  Counter(words) = {c}")

    # most_common(n) — n самых частых элементов (пары (элемент, счёт)).
    print(f"  most_common(2) = {c.most_common(2)}")

    # Обращение к несуществующему ключу НЕ бросает KeyError —
    # возвращает 0. Ключевая особенность Counter.
    print(f"  c['mango'] = {c['mango']}")   # 0, не KeyError!

    # update — добавить новые элементы.
    c.update(["cherry", "cherry"])
    print(f"  после update: {c}")

    # Арифметика Counter (как с мультимножествами):
    #   +  — сложение счётчиков
    #   -  — вычитание (только положительные результаты)
    #   &  — пересечение (минимум по каждому ключу)
    #   |  — объединение (максимум по каждому ключу)
    c2 = Counter({"apple": 1, "banana": 5})
    print(f"  c + c2 = {c + c2}")
    print(f"  c - c2 = {c - c2}")
    print(f"  c & c2 = {c & c2}")
    print(f"  c | c2 = {c | c2}")

    # elements() — итератор, повторяющий каждый элемент
    # столько раз, сколько он встречается.
    print(f"  list(c2.elements()) = {list(c2.elements())}")

    # total() — сумма всех счётчиков (Python 3.10+).
    print(f"  c.total() = {c.total()}")

    # Практический пример: проверка анаграмм.
    def is_anagram(a: str, b: str) -> bool:
        return Counter(a.lower()) == Counter(b.lower())

    print(f"  anagram('listen','silent') = {is_anagram('listen', 'silent')}")
    print(f"  anagram('hello','world')   = {is_anagram('hello', 'world')}")


def demo_defaultdict() -> None:
    """
    defaultdict — словарь, автоматически создающий значение
    при обращении к отсутствующему ключу.

    ЗАЧЕМ:
      Обычный dict бросает KeyError. defaultdict вызывает
      «фабрику» (функцию без аргументов) и создаёт значение.
      Убирает проверки «а есть ли ключ?».

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Группировка: словарь списков (defaultdict(list)).
      - Подсчёт: словарь int (defaultdict(int)).
      - Индексация: словарь множеств (defaultdict(set)).
    """
    print("\n--- defaultdict ---")

    # Фабрика list: новый ключ получает [].
    # Классический способ группировки без if key in dict.
    groups = defaultdict(list)
    pairs = [("fruit", "apple"), ("fruit", "banana"), ("veg", "carrot")]
    for category, item in pairs:
        groups[category].append(item)   # не нужно проверять наличие ключа!
    print(f"  defaultdict(list) = {dict(groups)}")

    # Фабрика int: новый ключ получает 0. Удобно для подсчёта.
    counts = defaultdict(int)
    for ch in "abracadabra":
        counts[ch] += 1
    print(f"  defaultdict(int)  = {dict(counts)}")

    # Фабрика set: новый ключ получает пустое множество.
    index = defaultdict(set)
    index["a"].add(1)
    index["a"].add(2)
    print(f"  defaultdict(set)  = {dict(index)}")

    # ЛОВУШКА: defaultdict МУТИРУЕТ словарь при чтении —
    # обращение к несуществующему ключу создаёт его.
    # Если это нежелательно, используйте .get() или обычный dict.


def demo_ordereddict_chainmap() -> None:
    """
    OrderedDict — словарь с запоминанием порядка вставки.
    (С Python 3.7 встроенный dict тоже сохраняет порядок,
    поэтому OrderedDict нужен реже — в основном для
    move_to_end() и сравнения с учётом порядка.)

    ChainMap — объединяет несколько словарей в одно
    представление БЕЗ копирования данных.
    Поиск идёт по цепочке; запись — только в первый словарь.

    КОГДА ИСПОЛЬЗОВАТЬ ChainMap:
      Слои конфигурации: аргументы CLI → пользовательские
      настройки → значения по умолчанию.
    """
    print("\n--- OrderedDict и ChainMap ---")

    od = OrderedDict()
    od["b"] = 2
    od["a"] = 1
    od["c"] = 3
    print(f"  OrderedDict: {od}")

    # move_to_end — переместить ключ в конец (или начало при last=False).
    od.move_to_end("b")
    print(f"  move_to_end('b'): {od}")

    # ---------- ChainMap ----------
    defaults = {"color": "blue", "size": 10}
    user_prefs = {"size": 12}
    env = {"color": "red"}

    # Порядок важен: env → user_prefs → defaults.
    config = ChainMap(env, user_prefs, defaults)
    print(f"\n  ChainMap: {dict(config)}")
    print(f"  config['color'] = {config['color']}")   # red (из env)
    print(f"  config['size']  = {config['size']}")    # 12 (из user_prefs)

    # new_child() — создать «дочерний» ChainMap с новым словарём
    # в начале цепочки (удобно для временных переопределений).
    child = config.new_child({"size": 99})
    print(f"  child['size'] = {child['size']}")      # 99
    print(f"  config['size'] = {config['size']}")    # 12 (родитель не изменился)

    # Запись в ChainMap меняет ТОЛЬКО первый словарь (env).
    config["size"] = 20
    print(f"  после config['size']=20: env={env}")
    print(f"  user_prefs не изменился: {user_prefs}")


# =====================================================================
# РАЗДЕЛ 2. ITERTOOLS
# =====================================================================

def demo_itertools_infinite() -> None:
    """
    Бесконечные итераторы itertools.

    ЗАЧЕМ:
      Поток значений «до востребования»: счётчики,
      периодические последовательности, повторения.

    ВАЖНО:
      Нельзя просто передать в list() — получите бесконечный цикл!
      Используйте islice() или break.
    """
    print("\n--- itertools: бесконечные итераторы ---")

    # count(start, step) — бесконечная арифметическая прогрессия.
    # count(10) -> 10, 11, 12, ...
    print("  count(10) первые 5:",
          list(itertools.islice(itertools.count(10), 5)))   # [10,11,12,13,14]

    # cycle(iterable) — бесконечно повторяет элементы.
    # cycle('ABC') -> A, B, C, A, B, C, A, ...
    print("  cycle('ABC') первые 7:",
          list(itertools.islice(itertools.cycle("ABC"), 7)))

    # repeat(elem, n) — повторяет elem n раз.
    # Если n не указан — бесконечно.
    print("  repeat('x', 5):", list(itertools.repeat("x", 5)))


def demo_itertools_terminating() -> None:
    """
    Завершающиеся итераторы itertools.
    Останавливаются на самом коротком входе или по условию.

    КОГДА ИСПОЛЬЗОВАТЬ:
      Обработка потоков данных без материализации списка в памяти.
      Особенно ценно для больших/бесконечных источников.
    """
    print("\n--- itertools: завершающиеся итераторы ---")

    # accumulate — накопленная свёртка. По умолчанию — сложение.
    print("  accumulate([1,2,3,4,5]) =",
          list(itertools.accumulate([1, 2, 3, 4, 5])))          # [1,3,6,10,15]
    # С функцией max — накопленный максимум.
    print("  accumulate([...], max) =",
          list(itertools.accumulate([3, 1, 4, 1, 5], max)))     # [3,3,4,4,5]
    # initial= — начальное значение (Python 3.8+).
    print("  accumulate(..., initial=10) =",
          list(itertools.accumulate([1, 2, 3], initial=10)))    # [10,11,13,16]

    # chain — склеить несколько итерируемых в один поток.
    print("  chain('AB','CD') =",
          list(itertools.chain("AB", "CD")))                    # ['A','B','C','D']
    # chain.from_iterable — то же, но принимает список списков.
    print("  chain.from_iterable =",
          list(itertools.chain.from_iterable([["A", "B"], ["C", "D"]])))

    # compress — оставить элементы data, где selectors истинен.
    print("  compress('ABCDEF', [1,0,1,0,1,1]) =",
          list(itertools.compress("ABCDEF", [1, 0, 1, 0, 1, 1])))  # A, C, E, F

    # dropwhile — пропускать, пока predicate истинен, затем выдать остальные.
    print("  dropwhile(<5, [1,4,6,3,8]) =",
          list(itertools.dropwhile(lambda x: x < 5, [1, 4, 6, 3, 8])))  # 6,3,8

    # takewhile — выдавать, пока predicate истинен.
    print("  takewhile(<5, [1,4,6,3,8]) =",
          list(itertools.takewhile(lambda x: x < 5, [1, 4, 6, 3, 8])))  # 1,4

    # filterfalse — оставить элементы, где predicate ЛОЖЕН.
    print("  filterfalse(<5, [1,4,6,3,8]) =",
          list(itertools.filterfalse(lambda x: x < 5, [1, 4, 6, 3, 8])))  # 6,8

    # groupby — группировать ПОСЛЕДОВАТЕЛЬНЫЕ элементы с одинаковым ключом.
    # ВАЖНО: вход должен быть ОТСОРТИРОВАН по ключу, иначе группы
    # разорвутся (это не groupby из SQL!).
    print("  groupby по длине ['A','B','DEF']:")
    for key, group in itertools.groupby(["A", "B", "DEF"], key=len):
        # len('A')=1, len('B')=1 → группа ['A','B'] с ключом 1;
        # len('DEF')=3 → группа ['DEF'] с ключом 3.
        print(f"    ключ={key}: {list(group)}")

    # islice — срез для итератора (как list[start:stop:step],
    # но БЕЗ создания списка). Экономит память.
    print("  islice(count(), 2, 6) =",
          list(itertools.islice(itertools.count(), 2, 6)))      # [2,3,4,5]

    # pairwise — пары соседних элементов (Python 3.10+).
    print("  pairwise('ABCD') =",
          list(itertools.pairwise("ABCD")))

    # starmap — как map, но распаковывает кортежи аргументов: func(*args).
    print("  starmap(pow, [(2,3),(3,2)]) =",
          list(itertools.starmap(pow, [(2, 3), (3, 2)])))       # [8, 9]

    # zip_longest — как zip, но идёт до самого длинного,
    # заполняя пропуски fillvalue.
    print("  zip_longest('AB','xyz',fillvalue='-') =",
          list(itertools.zip_longest("AB", "xyz", fillvalue="-")))

    # tee — создать n независимых итераторов из одного.
    # Полезно, если нужно пройти по потоку несколько раз.
    it1, it2 = itertools.tee([1, 2, 3], 2)
    print(f"  tee: it1={list(it1)}, it2={list(it2)}")


def demo_itertools_combinatoric() -> None:
    """
    Комбинаторные итераторы itertools.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Перебор всех вариантов: тестирование, расписания,
        комбинаторные задачи, генерация паролей/ключей.
      - Все они ЛЕНИВЫЕ: не создают список заранее.
    """
    print("\n--- itertools: комбинаторные итераторы ---")

    # product — декартово произведение (все комбинации элементов).
    print("  product('AB', '12') =",
          list(itertools.product("AB", "12")))          # A1, A2, B1, B2

    # permutations — перестановки длины r (порядок важен, без повторений).
    print("  permutations('ABC', 2) =",
          list(itertools.permutations("ABC", 2)))

    # combinations — сочетания длины r (порядок НЕ важен, без повторений).
    print("  combinations('ABC', 2) =",
          list(itertools.combinations("ABC", 2)))

    # combinations_with_replacement — сочетания С повторениями
    # (элементы могут повторяться).
    print("  combinations_with_replacement('AB', 2) =",
          list(itertools.combinations_with_replacement("AB", 2)))

    # ЛОВУШКА: итераторы itertools ОДНОРАЗОВЫЕ.
    # После прохода они исчерпаны. Если нужен повторный проход —
    # сохраните в list или используйте tee().


# =====================================================================
# РАЗДЕЛ 3. FUNCTOOLS
# =====================================================================

def demo_lru_cache() -> None:
    """
    lru_cache — декоратор, кеширующий результаты функции.

    ЗАЧЕМ:
      Если функция часто вызывается с одинаковыми аргументами
      и работает долго — результат берётся из кеша мгновенно.
      LRU (Least Recently Used) — при переполнении удаляется
      самый давно использованный элемент.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Рекурсивные алгоритмы (Фибоначчи, динамическое
        программирование).
      - Дорогие вычисления с повторяющимися параметрами.
      - Запросы к внешним ресурсам с одинаковыми аргументами.
    """
    print("\n--- functools.lru_cache ---")

    @lru_cache(maxsize=128)   # maxsize=None — без ограничения размера
    def fib(n: int) -> int:
        if n < 2:
            return n
        return fib(n - 1) + fib(n - 2)

    print(f"  fib(30) = {fib(30)}")   # мгновенно, хотя без кеша — миллионы вызовов

    # cache_info() — статистика кеша: hits, misses, maxsize, currsize.
    print(f"  cache_info: {fib.cache_info()}")

    # cache_clear() — очистить кеш (например, после изменения данных).
    fib.cache_clear()
    print(f"  после cache_clear: {fib.cache_info()}")

    # ВАЖНО: аргументы функции должны быть ХЕШИРУЕМЫМИ
    # (int, str, tuple, frozenset). list/dict не подойдут.

    # cache = lru_cache(maxsize=None) — сахар для неограниченного кеша.
    @cache
    def square(n: int) -> int:
        return n * n

    print(f"  square(5) = {square(5)}")


def demo_partial() -> None:
    """
    partial — «заморозить» часть аргументов функции,
    получив новую функцию с меньшим числом параметров.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Адаптация функции под сигнатуру, ожидаемую
        другой библиотекой (callback без аргументов и т.п.).
      - Частое использование функции с фиксированными параметрами.
    """
    print("\n--- functools.partial ---")

    def power(base: int, exponent: int) -> int:
        return base ** exponent

    # Фиксируем exponent=2 → получаем функцию square(x) = x².
    square = partial(power, exponent=2)
    cube = partial(power, exponent=3)
    print(f"  square(5) = {square(5)}")
    print(f"  cube(3)   = {cube(3)}")

    # Классическое применение: int с фиксированным основанием.
    int_base2 = partial(int, base=2)
    print(f"  int_base2('101') = {int_base2('101')}")   # 5


def demo_reduce() -> None:
    """
    reduce — свернуть последовательность в одно значение.

    ЗАЧЕМ:
      Последовательно применяет функцию к паре «аккумулятор + элемент»:
      reduce(lambda x,y: x+y, [1,2,3,4]) = ((1+2)+3)+4 = 10.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Свёртки, не покрытые встроенными sum/prod/min/max.
      - Сложные агрегаты (композиция функций, объединение словарей).

    ЛОВУШКА:
      Для пустой последовательности без initializer бросит TypeError.
    """
    print("\n--- functools.reduce ---")

    from operator import add, mul

    print(f"  reduce(add, [1,2,3,4])    = {reduce(add, [1, 2, 3, 4])}")
    print(f"  reduce(mul, [1,2,3,4])    = {reduce(mul, [1, 2, 3, 4])}")
    print(f"  reduce(max, [3,1,4,1,5])  = {reduce(max, [3, 1, 4, 1, 5])}")
    # С initializer: reduce(add, [1,2,3], 10) = 16
    print(f"  reduce(add, [1,2,3], 10)  = {reduce(add, [1, 2, 3], 10)}")


def demo_wraps_cmp_total() -> None:
    """
    wraps, cmp_to_key, total_ordering.

    wraps — сохраняет метаданные (__name__, __doc__) при декорировании.
    cmp_to_key — превращает старую cmp-функцию в key-функцию.
    total_ordering — генерирует все методы сравнения по __eq__ и одному.
    """
    print("\n--- functools: wraps / cmp_to_key / total_ordering ---")

    # ---------- wraps ----------
    def my_decorator(func):
        @wraps(func)   # без @wraps имя стало бы 'wrapper'
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper

    @my_decorator
    def greet(name: str) -> str:
        """Приветствие по имени."""
        return f"Hello, {name}"

    print(f"  greet.__name__ = {greet.__name__}")
    print(f"  greet.__doc__  = {greet.__doc__!r}")

    # ---------- cmp_to_key ----------
    # Старый стиль: функция cmp(a, b) возвращает -1/0/1.
    # cmp_to_key превращает её в key-функцию для sorted/min/max.
    def compare_lengths(a: str, b: str) -> int:
        return (len(a) > len(b)) - (len(a) < len(b))

    words = ["apple", "fig", "banana"]
    print(f"  sorted по длине: {sorted(words, key=cmp_to_key(compare_lengths))}")

    # ---------- total_ordering ----------
    # Достаточно определить __eq__ и ОДИН метод (__lt__/__le__/__gt__/__ge__) —
    # остальные сгенерируются автоматически.
    @total_ordering
    class Version:
        def __init__(self, major: int, minor: int) -> None:
            self.major, self.minor = major, minor

        def __eq__(self, other) -> bool:
            return (self.major, self.minor) == (other.major, other.minor)

        def __lt__(self, other) -> bool:
            return (self.major, self.minor) < (other.major, other.minor)

    v1, v2 = Version(1, 2), Version(1, 10)
    print(f"  Version(1,2) < Version(1,10)? {v1 < v2}")
    print(f"  Version(1,2) <= Version(1,2)? {Version(1, 2) <= Version(1, 2)}")


# =====================================================================
# РАЗДЕЛ 4. DATACLASSES
# =====================================================================

def demo_dataclasses_basic() -> None:
    """
    @dataclass автоматически генерирует __init__, __repr__, __eq__
    на основе аннотаций полей.

    ЗАЧЕМ:
      Убирает десятки строк шаблонного кода. Класс данных
      становится декларативным: просто перечисляем поля.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Классы, основная задача которых — ХРАНИТЬ ДАННЫЕ:
        конфиги, DTO, результаты запросов, модели предметной области.
      - НЕ подходит для классов с активной логикой и сложным
        поведением (тогда — обычный класс).
    """
    print("\n--- dataclasses: базовое использование ---")

    @dataclass
    class Point:
        x: int
        y: int
        z: int = 0    # значение по умолчанию

    p = Point(1, 2)
    print(f"  p = {p}")                     # Point(x=1, y=2, z=0)
    print(f"  p.x = {p.x}")                 # доступ как у обычного объекта
    print(f"  Point(1,2) == Point(1,2)? {Point(1, 2) == Point(1, 2)}")  # True


def demo_dataclasses_field() -> None:
    """
    field() и default_factory — настройка полей.

    ЗАЧЕМ:
      Для изменяемых значений по умолчанию (list, dict, set)
      нельзя писать `items: list = []` — Python не разрешает
      изменяемые дефолты в аргументах функций.
      Нужно field(default_factory=list): фабрика вызывается
      ПРИ КАЖДОМ создании экземпляра.

    ПАРАМЕТРЫ field():
      default           — простое (неизменяемое) значение по умолчанию
      default_factory   — функция без аргументов, создающая значение
      init=False        — поле не включается в __init__
      repr=False        — поле не показывается в __repr__
      compare=False     — поле не участвует в сравнении ==
      hash=None         — включать ли поле в __hash__
    """
    print("\n--- dataclasses: field и default_factory ---")

    @dataclass
    class Order:
        id: int
        items: list = field(default_factory=list)   # новый список на каждый Order
        meta: dict = field(default_factory=dict)    # новый словарь на каждый Order

    o1 = Order(1)
    o2 = Order(2)
    o1.items.append("яблоко")
    print(f"  o1.items = {o1.items}")
    print(f"  o2.items = {o2.items}")   # пустой — фабрика создала независимый список


def demo_dataclasses_post_init() -> None:
    """
    __post_init__ — пост-инициализация.

    ЗАЧЕМ:
      Когда после автоматического __init__ нужно что-то доделать:
      провалидировать, вычислить производное поле, преобразовать типы.
      __post_init__ вызывается СРАЗУ ПОСЛЕ сгенерированного __init__.
    """
    print("\n--- dataclasses: __post_init__ ---")

    @dataclass
    class Rectangle:
        width: float
        height: float
        area: float = field(init=False)   # не в __init__, вычислим сами

        def __post_init__(self) -> None:
            if self.width <= 0 or self.height <= 0:
                raise ValueError("Размеры должны быть положительными")
            self.area = self.width * self.height

    r = Rectangle(3, 4)
    print(f"  r = {r}")                # area уже вычислено
    print(f"  r.area = {r.area}")        # 12.0

    # Валидация работает:
    try:
        Rectangle(-1, 4)
    except ValueError as exc:
        print(f"  валидация: {exc}")


def demo_dataclasses_options() -> None:
    """
    Дополнительные возможности dataclasses:
    frozen, order, asdict, astuple, replace.
    """
    print("\n--- dataclasses: frozen/order/asdict/replace ---")

    # ---------- frozen=True ----------
    # Делает экземпляр НЕИЗМЕНЯЕМЫМ (как namedtuple, но с методами).
    # Попытка изменить поле → FrozenInstanceError.
    @dataclass(frozen=True)
    class Config:
        host: str
        port: int = 8080

    cfg = Config("localhost")
    print(f"  frozen Config: {cfg}")
    try:
        cfg.port = 9090
    except Exception as exc:
        print(f"  попытка изменить: {type(exc).__name__}: {exc}")

    # ---------- order=True ----------
    # Генерирует методы сравнения (__lt__, __le__, __gt__, __ge__).
    @dataclass(order=True)
    class Version:
        major: int
        minor: int

    print(f"  Version(1,2) < Version(1,10)? {Version(1, 2) < Version(1, 10)}")

    # ---------- asdict / astuple ----------
    # Превратить dataclass в dict / tuple (рекурсивно для вложенных).
    @dataclass
    class Point:
        x: int
        y: int
        z: int = 0

    p = Point(1, 2)
    print(f"  asdict(p)  = {asdict(p)}")    # {'x': 1, 'y': 2, 'z': 0}
    print(f"  astuple(p) = {astuple(p)}")   # (1, 2, 0)

    # ---------- replace() ----------
    # Создать НОВЫЙ экземпляр с заменёнными полями.
    p2 = replace(p, x=10)
    print(f"  replace(p, x=10) = {p2}")     # исходный p не изменился
    print(f"  p = {p}")


# =====================================================================
# РАЗДЕЛ 5. HEAPQ
# =====================================================================

def demo_heapq_basic() -> None:
    """
    heapq — очередь с приоритетом на основе списка (MIN-куча).

    ЗАЧЕМ:
      heap[0] всегда содержит НАИМЕНЬШИЙ элемент.
      Вставка и извлечение минимума — O(log n).
      Не требует полной сортировки.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Очереди задач с приоритетами.
      - Алгоритм Дейкстры (кратчайшие пути).
      - Слияние отсортированных потоков.
      - Выбор top-N элементов.
      - Планировщики.
    """
    print("\n--- heapq: базовые операции ---")

    # heapify(list) — превратить список в кучу за O(n).
    heap = [5, 1, 8, 3, 2]
    heapq.heapify(heap)
    print(f"  heapify: {heap}")        # [1, 2, 8, 3, 5], heap[0] = 1 (минимум)

    # heappush — добавить элемент за O(log n).
    heapq.heappush(heap, 0)
    print(f"  heappush(0): {heap}")

    # heappop — извлечь минимальный элемент за O(log n).
    print(f"  heappop() = {heapq.heappop(heap)}")
    print(f"  после: {heap}")

    # heappushpop — push + pop за один проход (эффективнее).
    # Возвращает МЕНЬШЕЕ из {новый элемент, текущий минимум}.
    print(f"  heappushpop(4) = {heapq.heappushpop(heap, 4)}")

    # heapreplace — pop + push за один проход (эффективнее).
    # Возвращает СТАРЫЙ минимум ДО вставки, даже если новый меньше.
    print(f"  heapreplace(9) = {heapq.heapreplace(heap, 9)}")


def demo_heapq_nlargest() -> None:
    """
    nsmallest / nlargest — выбор top-N без полной сортировки.

    КОГДА ИСПОЛЬЗОВАТЬ:
      Когда n << len(списка). Работает за O(n log k),
      где k — размер выборки. Быстрее, чем sorted()[:n].
    """
    print("\n--- heapq: nsmallest / nlargest ---")

    data = [10, 3, 7, 1, 9, 4, 8]
    print(f"  nsmallest(3) = {heapq.nsmallest(3, data)}")
    print(f"  nlargest(3)  = {heapq.nlargest(3, data)}")


def demo_heapq_merge() -> None:
    """
    merge — слияние отсортированных итераторов.

    ЗАЧЕМ:
      Слить несколько ОТСОРТИРОВАННЫХ потоков в один,
      не загружая всё в память.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Слияние отсортированных файлов/потоков.
      - Ленивое чтение из нескольких источников.
    """
    print("\n--- heapq: merge ---")

    a = [1, 4, 7]
    b = [2, 5, 8]
    print(f"  merge([1,4,7], [2,5,8]) = {list(heapq.merge(a, b))}")


def demo_heapq_priority_queue() -> None:
    """
    Очередь с приоритетом на кортежах.

    Классический приём: хранить в куче кортежи (приоритет, задача).
    Сравнение идёт сначала по приоритету, потом по задаче
    (если приоритеты равны).

    ЛОВУШКИ:
      1. Если приоритеты ОДИНАКОВЫ, а задачи не сравнимы
         (пользовательские объекты без __lt__), будет TypeError.
         Решение — добавить уникальный счётчик: (prio, counter, task).
      2. heapq — MIN-куча. Для max-кучи храните отрицательные
         приоритеты или используйте _heapify_max (Python 3.14+,
         приватный API).
    """
    print("\n--- heapq: очередь с приоритетом ---")

    tasks = []
    heapq.heappush(tasks, (2, "средняя задача"))
    heapq.heappush(tasks, (1, "важная задача"))
    heapq.heappush(tasks, (3, "низкий приоритет"))

    while tasks:
        priority, task = heapq.heappop(tasks)
        print(f"  приоритет {priority}: {task}")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """
    Прогоняет все демонстрации подряд.
    """
    print("=" * 60)
    print("CONTAINERS / ITERATORS — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    # --- collections ---
    print("\n" + "#" * 60)
    print("# COLLECTIONS")
    print("#" * 60)
    demo_namedtuple()
    demo_deque()
    demo_counter()
    demo_defaultdict()
    demo_ordereddict_chainmap()

    # --- itertools ---
    print("\n" + "#" * 60)
    print("# ITERTOOLS")
    print("#" * 60)
    demo_itertools_infinite()
    demo_itertools_terminating()
    demo_itertools_combinatoric()

    # --- functools ---
    print("\n" + "#" * 60)
    print("# FUNCTOOLS")
    print("#" * 60)
    demo_lru_cache()
    demo_partial()
    demo_reduce()
    demo_wraps_cmp_total()

    # --- dataclasses ---
    print("\n" + "#" * 60)
    print("# DATACLASSES")
    print("#" * 60)
    demo_dataclasses_basic()
    demo_dataclasses_field()
    demo_dataclasses_post_init()
    demo_dataclasses_options()

    # --- heapq ---
    print("\n" + "#" * 60)
    print("# HEAPQ")
    print("#" * 60)
    demo_heapq_basic()
    demo_heapq_nlargest()
    demo_heapq_merge()
    demo_heapq_priority_queue()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
