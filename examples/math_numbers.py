# -*- coding: utf-8 -*-
"""
====================================================================
МАТЕМАТИЧЕСКИЕ МОДУЛИ СТАНДАРТНОЙ БИБЛИОТЕКИ PYTHON
====================================================================

Демонстрируются:
- math       — обычные математические функции (int/float)
- statistics — средние, медианы, дисперсия, стандартное отклонение
- decimal    — точная десятичная арифметика (деньги, финансы)
- fractions  — рациональные числа (точные дроби)
- random     — генерация псевдослучайных чисел
- cmath      — математика комплексных чисел

Запуск:
    python math_demo.py
====================================================================
"""

import math
# math — базовые математические функции.
# РАБОТАЕТ ТОЛЬКО С int И float. Для комплексных чисел — cmath.
# Все возвращаемые значения, кроме особо оговорённых, — float.

import statistics
# statistics — статистические функции: средние, медианы, моды,
# дисперсия, стандартное отклонение, корреляция, квантили.
# Поддерживает int, float, Decimal, Fraction.

from decimal import Decimal, getcontext, localcontext, ROUND_HALF_UP
# Decimal — число с фиксированной десятичной точкой.
# В отличие от float (двоичная дробь), хранит число в десятичном виде,
# поэтому 0.1 + 0.2 == Decimal('0.3') — без «мусора».
# getcontext() — текущий контекст (точность, округление).
# localcontext() — временно изменить контекст в блоке with.

from fractions import Fraction
# Fraction — рациональное число (дробь) вида числитель/знаменатель.
# Точная арифметика без потери точности.

import random
# random — псевдослучайные числа (Mersenne Twister).
# НЕ подходит для криптографии — для этого secrets.

import cmath
# cmath — математика для комплексных чисел (complex).
# Функции те же, что в math, но принимают и возвращают complex.


# =====================================================================
# 1. МОДУЛЬ MATH
# =====================================================================
def demo_math() -> None:
    """
    Основные функции math: степени, корни, логарифмы, тригонометрия,
    округление, комбинаторика, проверки.
    """
    print("\n" + "=" * 60)
    print("1. МОДУЛЬ MATH")
    print("=" * 60)

    # ---------- Константы ----------
    # math.pi — число π ≈ 3.14159...
    # math.e  — число Эйлера ≈ 2.71828...
    # math.tau — 2π ≈ 6.28318... (удобно для углов в радианах)
    # math.inf — положительная бесконечность
    # math.nan — «не число» (Not a Number)
    print(f"  π = {math.pi:.6f}")
    print(f"  e = {math.e:.6f}")
    print(f"  τ = {math.tau:.6f}")
    print(f"  inf = {math.inf}, nan = {math.nan}")

    # ---------- Степени и корни ----------
    # math.sqrt(x) — квадратный корень. Эквивалент x ** 0.5,
    # но работает быстрее и точнее.
    # math.pow(x, y) — x в степени y (всегда float).
    # Для целых степеней лучше оператор ** или встроенный pow() —
    # они дают точный int-результат.
    print(f"\n  sqrt(16)      = {math.sqrt(16)}")
    print(f"  pow(2, 10)    = {math.pow(2, 10)}")
    print(f"  2 ** 10       = {2 ** 10} (int, точнее для целых)")
    # math.cbrt(x) — кубический корень (Python 3.11+)
    print(f"  cbrt(27)      = {math.cbrt(27):.1f}")

    # ---------- Логарифмы ----------
    # math.log(x, base) — логарифм по основанию base (по умолчанию e).
    # math.log2(x)  — логарифм по основанию 2.
    # math.log10(x) — логарифм по основанию 10.
    # math.log1p(x) — ln(1 + x), точен для малых x.
    print(f"\n  log(e)        = {math.log(math.e):.1f}")
    print(f"  log2(1024)    = {math.log2(1024):.1f}")
    print(f"  log10(1000)   = {math.log10(1000):.1f}")

    # ---------- Округление ----------
    # math.ceil(x)  — наименьшее целое >= x (вверх).
    # math.floor(x) — наибольшее целое <= x (вниз).
    # math.trunc(x) — отбросить дробную часть (к нулю).
    # math.modf(x)  — вернуть (дробная_часть, целая_часть).
    print(f"\n  ceil(2.3)     = {math.ceil(2.3)}")
    print(f"  floor(2.7)    = {math.floor(2.7)}")
    print(f"  trunc(-2.7)   = {math.trunc(-2.7)}")
    print(f"  modf(2.75)    = {math.modf(2.75)}")

    # ---------- Тригонометрия ----------
    # Все углы — в РАДИАНАХ, не в градусах.
    # math.radians(x) — градусы -> радианы.
    # math.degrees(x) — радианы -> градусы.
    # Обратные функции: asin, acos, atan, atan2.
    print(f"\n  sin(π/2)      = {math.sin(math.pi / 2):.1f}")
    print(f"  cos(0)        = {math.cos(0):.1f}")
    print(f"  tan(π/4)      = {math.tan(math.pi / 4):.4f}")
    print(f"  radians(180)  = {math.radians(180):.4f}")
    print(f"  degrees(π)    = {math.degrees(math.pi):.1f}")
    # atan2(y, x) — угол точки (x, y) относительно оси X.
    # Удобнее, чем atan(y/x): учитывает знаки и четверть.
    print(f"  atan2(1, 1)   = {math.degrees(math.atan2(1, 1)):.1f}°")

    # ---------- Гиперболические функции ----------
    # sinh, cosh, tanh и обратные — asinh, acosh, atanh.
    print(f"\n  sinh(1)       = {math.sinh(1):.4f}")
    print(f"  cosh(1)       = {math.cosh(1):.4f}")
    print(f"  tanh(1)       = {math.tanh(1):.4f}")

    # ---------- Комбинаторика ----------
    # math.factorial(n) — n! (только для неотрицательных int).
    # math.comb(n, k)   — число сочетаний C(n, k) = n!/(k!(n-k)!).
    # math.perm(n, k)   — число размещений P(n, k) = n!/(n-k)!.
    # math.gcd(*ints)   — наибольший общий делитель.
    # math.lcm(*ints)   — наименьшее общее кратное.
    print(f"\n  factorial(5)  = {math.factorial(5)}")
    print(f"  comb(5, 2)    = {math.comb(5, 2)}")
    print(f"  perm(5, 2)    = {math.perm(5, 2)}")
    print(f"  gcd(12, 18)   = {math.gcd(12, 18)}")
    print(f"  lcm(12, 18)   = {math.lcm(12, 18)}")

    # ---------- Суммы и произведения ----------
    # math.fsum(iterable) — точная сумма float-чисел.
    # Обычное sum() накапливает ошибку округления.
    # math.prod(iterable) — произведение элементов.
    # math.dist(p, q) — евклидово расстояние между точками.
    # math.hypot(*coords) — длина вектора (гипотенуза).
    print(f"\n  fsum([0.1, 0.2, 0.3]) = {math.fsum([0.1, 0.2, 0.3])}")
    print(f"  prod([1,2,3,4])       = {math.prod([1, 2, 3, 4])}")
    print(f"  dist((0,0), (3,4))    = {math.dist((0, 0), (3, 4))}")
    print(f"  hypot(3, 4)           = {math.hypot(3, 4)}")

    # ---------- Проверки ----------
    # math.isclose(a, b) — «почти равны» с учётом погрешности float.
    # math.isinf(x), math.isnan(x) — бесконечность / NaN.
    # math.isfinite(x) — конечное число (не inf, не nan).
    print(f"\n  isclose(0.1+0.2, 0.3) = {math.isclose(0.1 + 0.2, 0.3)}")
    print(f"  isinf(inf)            = {math.isinf(math.inf)}")
    print(f"  isnan(nan)            = {math.isnan(math.nan)}")

    # ---------- Специальные ----------
    # math.gamma(x) — гамма-функция (обобщение факториала).
    # math.erf(x)   — функция ошибок (в статистике).
    # math.comb и factorial — точные, возвращают int.
    print(f"\n  gamma(5)      = {math.gamma(5):.1f}  (== 4!)")
    print(f"  erf(0)        = {math.erf(0):.4f}")

    # ---------- Важное ограничение ----------
    # math НЕ работает с комплексными числами:
    try:
        math.sqrt(-1)
    except ValueError as exc:
        print(f"\n  math.sqrt(-1) -> ValueError: {exc}")
        print("  Для комплексных — используйте cmath.sqrt(-1).")


# =====================================================================
# 2. МОДУЛЬ STATISTICS
# =====================================================================
def demo_statistics() -> None:
    """
    Статистические функции: средние, медианы, моды, разброс.
    """
    print("\n" + "=" * 60)
    print("2. МОДУЛЬ STATISTICS")
    print("=" * 60)

    data = [2, 4, 4, 4, 5, 5, 7, 9]

    # ---------- Меры центральной тенденции ----------
    # mean(data)    — арифметическое среднее (сумма / количество).
    # fmean(data)   — то же, но быстрее (всегда float, 3.8+).
    # median(data)  — медиана (середина отсортированного ряда).
    #               Для чётного количества — среднее двух центральных.
    # median_low    — нижняя медиана (реальный элемент).
    # median_high   — верхняя медиана (реальный элемент).
    # mode(data)    — мода (самое частое значение).
    # multimode     — список всех мод (если их несколько).
    print(f"  mean     = {statistics.mean(data)}")
    print(f"  fmean    = {statistics.fmean(data)}")
    print(f"  median   = {statistics.median(data)}")
    print(f"  median_low  = {statistics.median_low(data)}")
    print(f"  median_high = {statistics.median_high(data)}")
    print(f"  mode     = {statistics.mode(data)}")
    print(f"  multimode= {statistics.multimode(data)}")

    # ---------- Меры разброса ----------
    # variance(data)  — выборочная дисперсия (делим на n-1).
    # stdev(data)     — выборочное стандартное отклонение (sqrt variance).
    # pvariance(data) — дисперсия генеральной совокупности (делим на n).
    # pstdev(data)    — стандартное отклонение совокупности.
    print(f"\n  variance  = {statistics.variance(data):.4f} (выборочная)")
    print(f"  stdev     = {statistics.stdev(data):.4f}")
    print(f"  pvariance = {statistics.pvariance(data):.4f} (совокупность)")
    print(f"  pstdev    = {statistics.pstdev(data):.4f}")

    # ---------- Дополнительно ----------
    # quantiles(data, n) — квантили (разбиение на n равных частей).
    # correlation(x, y)  — коэффициент корреляции Пирсона.
    # covariance(x, y)   — ковариация.
    # linear_regression  — линейная регрессия (наклон, сдвиг).
    x = [1, 2, 3, 4, 5]
    y = [2, 4, 5, 4, 5]
    print(f"\n  quantiles(4) = {statistics.quantiles(data, n=4)}")
    print(f"  correlation  = {statistics.correlation(x, y):.4f}")
    print(f"  covariance   = {statistics.covariance(x, y):.4f}")
    slope, intercept = statistics.linear_regression(x, y)
    print(f"  regression: y = {slope:.2f}*x + {intercept:.2f}")

    # ---------- Типы данных ----------
    # statistics поддерживает Decimal и Fraction — в отличие от math,
    # который приводит всё к float.
    # Это важно для финансовых расчётов.
    from decimal import Decimal as D
    dec_data = [D("0.5"), D("0.75"), D("0.625"), D("0.375")]
    print(f"\n  mean(Decimal) = {statistics.mean(dec_data)}")
    # Результат — Decimal('0.5625'), точный.


# =====================================================================
# 3. МОДУЛЬ DECIMAL
# =====================================================================
def demo_decimal() -> None:
    """
    Decimal — точная десятичная арифметика.

    Зачем: float хранит числа в двоичной системе, поэтому
    0.1 + 0.2 != 0.3. Для денег, налогов, процентов это
    недопустимо. Decimal хранит десятичные дроби точно.
    """
    print("\n" + "=" * 60)
    print("3. МОДУЛЬ DECIMAL")
    print("=" * 60)

    # ---------- Проблема float ----------
    print(f"  float: 0.1 + 0.2 = {0.1 + 0.2!r}")
    print(f"  float: 0.1 + 0.2 == 0.3? {0.1 + 0.2 == 0.3}")
    # Decimal решает проблему:
    print(f"  Decimal: 0.1 + 0.2 = {Decimal('0.1') + Decimal('0.2')}")
    print(f"  Decimal: == 0.3? {Decimal('0.1') + Decimal('0.2') == Decimal('0.3')}")

    # ---------- Создание Decimal ----------
    # ВАЖНО: создавать Decimal нужно из СТРОКИ, а не из float!
    # Decimal(0.1) даст длинное «мусорное» число, потому что
    # float уже потерял точность до момента вызова Decimal.
    print(f"\n  Decimal('0.1')  = {Decimal('0.1')}")
    print(f"  Decimal(0.1)    = {Decimal(0.1)}  <-- «мусор» из float!")
    print(f"  Decimal('1.23') = {Decimal('1.23')}")
    print(f"  Decimal('1e-3') = {Decimal('1e-3')}")

    # ---------- Контекст: точность и округление ----------
    # getcontext() возвращает текущий контекст — глобальные
    # настройки для всех Decimal-операций в этом потоке.
    # По умолчанию: prec=28, rounding=ROUND_HALF_EVEN.
    ctx = getcontext()
    print(f"\n  Точность по умолчанию: prec={ctx.prec}")
    print(f"  Округление: {ctx.rounding}")

    # Можно менять точность глобально:
    getcontext().prec = 10
    print(f"  После prec=10: 1/7 = {Decimal(1) / Decimal(7)}")

    # Лучше — временно, через localcontext():
    # Внутри блока with действует новая точность,
    # после выхода — восстанавливается предыдущая.
    with localcontext() as ctx:
        ctx.prec = 50
        print(f"  localcontext(prec=50): 1/7 = {Decimal(1) / Decimal(7)}")
    # После блока — снова prec=10.
    print(f"  После выхода: prec={getcontext().prec}")

    # ---------- Округление ----------
    # Квантование: quantize() приводит число к нужному
    # количеству знаков после запятой.
    # Второй аргумент rounding= задаёт режим:
    #   ROUND_HALF_UP   — «школьное» округление (0.5 вверх)
    #   ROUND_HALF_EVEN — банковское (0.5 к чётному)
    #   ROUND_DOWN      — к нулю
    #   ROUND_CEILING   — вверх
    #   ROUND_FLOOR     — вниз
    print(f"\n  quantize: {Decimal('2.345').quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}")
    print(f"  quantize: {Decimal('2.345').quantize(Decimal('0.01'))}  (по умолчанию HALF_EVEN)")

    # ---------- Практический пример: деньги ----------
    # Классический сценарий: цена * количество + налог.
    price = Decimal("19.99")
    qty = Decimal("3")
    tax_rate = Decimal("0.20")
    total = price * qty
    tax = (total * tax_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    print(f"\n  Цена: {price} x {qty} = {total}")
    print(f"  Налог 20%: {tax}")
    print(f"  Итого: {total + tax}")

    # ---------- Сравнение и преобразования ----------
    # Decimal можно сравнивать с int/float (осторожно с float).
    # float(Decimal) — обратно в float (потеря точности!).
    # int(Decimal)   — отбрасывает дробную часть.
    print(f"\n  Decimal('2.5') == 2.5? {Decimal('2.5') == 2.5}")
    print(f"  float(Decimal('0.1')) = {float(Decimal('0.1'))}")
    print(f"  int(Decimal('3.9'))   = {int(Decimal('3.9'))}")


# =====================================================================
# 4. МОДУЛЬ FRACTIONS
# =====================================================================
def demo_fractions() -> None:
    """
    Fraction — точные рациональные числа (дроби).

    Зачем: 1/3 нельзя точно представить ни в float, ни в Decimal.
    Fraction хранит числитель и знаменатель отдельно и
    выполняет арифметику точно.
    """
    print("\n" + "=" * 60)
    print("4. МОДУЛЬ FRACTIONS")
    print("=" * 60)

    # ---------- Создание ----------
    # Fraction(numerator, denominator) — явная дробь.
    # Fraction(number) — из int/float/Decimal (с ограничениями).
    # Fraction(string) — из строки "3/7", "0.5", "1e-3".
    f1 = Fraction(1, 3)          # 1/3
    f2 = Fraction(2, 6)          # автоматически сократится до 1/3
    f3 = Fraction("3/7")         # из строки
    f4 = Fraction(0.5)           # из float (0.5 точно в двоичной)
    f5 = Fraction("0.25")        # из десятичной строки — точно
    print(f"  Fraction(1, 3)   = {f1}")
    print(f"  Fraction(2, 6)   = {f2}  (сократилось)")
    print(f"  Fraction('3/7')  = {f3}")
    print(f"  Fraction(0.5)    = {f4}")
    print(f"  Fraction('0.25') = {f5}")

    # ---------- Ловушка: Fraction(float) ----------
    # float 0.1 — это не ровно 1/10, а двоичная дробь.
    # Поэтому Fraction(0.1) даст огромные числитель/знаменатель.
    # Для точного 1/10 используйте Fraction("0.1") или Fraction(1, 10).
    print(f"\n  Fraction(0.1)   = {Fraction(0.1)}  <-- НЕ 1/10!")
    print(f"  Fraction('0.1') = {Fraction('0.1')}  <-- точно 1/10")

    # ---------- Арифметика ----------
    # Fraction поддерживает +, -, *, /, **, сравнения — как обычные числа.
    # Результат всегда сокращённая дробь.
    a = Fraction(1, 3)
    b = Fraction(1, 6)
    print(f"\n  1/3 + 1/6 = {a + b}")
    print(f"  1/3 - 1/6 = {a - b}")
    print(f"  1/3 * 1/6 = {a * b}")
    print(f"  1/3 / 1/6 = {a / b}")
    print(f"  (1/3) ** 2 = {a ** 2}")
    print(f"  1/3 < 1/2? {a < Fraction(1, 2)}")

    # ---------- Свойства ----------
    # numerator   — числитель (всегда в сокращённой дроби).
    # denominator — знаменатель (всегда положительный).
    # Оба доступны как атрибуты.
    print(f"\n  {a}: numerator={a.numerator}, denominator={a.denominator}")

    # ---------- Преобразования ----------
    # float(f) — в float (потеря точности).
    # int(f)   — целая часть (отбрасывает дробную).
    # round(f, n) — округление до n знаков (возвращает Fraction).
    print(f"\n  float(1/3)   = {float(a):.6f}")
    print(f"  int(7/3)     = {int(Fraction(7, 3))}")
    print(f"  round(1/3, 2)= {round(a, 2)}")

    # ---------- Практический пример ----------
    # Задача: разделить 100 рублей на троих поровну.
    # С float: 100/3 = 33.33333... — бесконечная дробь.
    # С Fraction: результат точный, можно показать как 100/3.
    share = Fraction(100, 3)
    print(f"\n  100 / 3 = {share}  (точно)")

    # ---------- limit_denominator ----------
    # Метод ограничивает знаменатель — полезно, чтобы
    # «угадать» простую дробь, близкую к числу.
    # Например, 0.333333... -> 1/3.
    approx = Fraction(0.333333).limit_denominator(10)
    print(f"  limit_denominator(10): {approx}")


# =====================================================================
# 5. МОДУЛЬ RANDOM
# =====================================================================
def demo_random() -> None:
    """
    Генерация псевдослучайных чисел.

    ВАЖНО: модуль использует Mersenne Twister — детерминированный
    алгоритм. Он НЕ подходит для паролей, токенов и криптографии.
    Для безопасности — модуль secrets (os.urandom).
    """
    print("\n" + "=" * 60)
    print("5. МОДУЛЬ RANDOM")
    print("=" * 60)

    # ---------- Зерно (seed) ----------
    # seed(a) задаёт начальное состояние генератора.
    # С одинаковым seed последовательность будет одинаковой —
    # это нужно для воспроизводимости (тесты, отладка).
    # Без seed используется системное время/случайный источник.
    random.seed(42)
    print(f"  seed(42) -> {random.random():.6f}")

    # ---------- Базовые числа ----------
    # random()          — float в [0.0, 1.0)
    # uniform(a, b)     — float в [a, b] (или [a, b))
    # randint(a, b)     — целое в [a, b] (включительно!)
    # randrange(start, stop, step) — как range, но случайный выбор
    # gauss(mu, sigma)  — нормальное распределение
    print(f"\n  random()        = {random.random():.6f}")
    print(f"  uniform(1, 10)  = {random.uniform(1, 10):.4f}")
    print(f"  randint(1, 6)   = {random.randint(1, 6)}")
    print(f"  randrange(0, 100, 5) = {random.randrange(0, 100, 5)}")
    print(f"  gauss(0, 1)     = {random.gauss(0, 1):.4f}")

    # ---------- Работа с последовательностями ----------
    # choice(seq)       — случайный элемент (IndexError если пусто).
    # choices(seq, k=n) — n элементов с возвращением (можно с весами).
    # sample(seq, k=n)  — n УНИКАЛЬНЫХ элементов (без возвращения).
    # shuffle(seq)      — перемешать список НА МЕСТЕ (возвращает None).
    print(f"\n  choice(['a','b','c']) = {random.choice(['a', 'b', 'c'])}")
    print(f"  choices k=3           = {random.choices(['a', 'b', 'c'], k=3)}")
    print(f"  sample k=2            = {random.sample(range(10), k=2)}")

    # shuffle изменяет список на месте — не забывайте про это!
    deck = [1, 2, 3, 4, 5]
    random.shuffle(deck)
    print(f"  shuffle: {deck}")

    # choices с весами: элементы выбираются с заданной вероятностью.
    # weights можно задавать и через cum_weights (накопленные).
    print(f"  choices с весами: {random.choices(['A', 'B', 'C'], weights=[1, 2, 7], k=5)}")

    # ---------- SystemRandom ----------
    # Использует os.urandom() — «настоящий» источник энтропии ОС.
    # Медленнее, но криптографически стойкий.
    # Для паролей/токенов лучше всё же secrets (обёртка над этим).
    sysrand = random.SystemRandom()
    print(f"\n  SystemRandom randint: {sysrand.randint(1, 100)}")

    # ---------- Важное предупреждение ----------
    # Глобальный генератор random — общий на процесс.
    # В многопоточном коде безопаснее создавать свой экземпляр:
    #   rng = random.Random(seed)
    #   rng.random()
    # Это изолирует состояние.


# =====================================================================
# 6. МОДУЛЬ CMATH
# =====================================================================
def demo_cmath() -> None:
    """
    Математика комплексных чисел.

    Комплексное число z = a + bj, где a — вещественная часть,
    b — мнимая. В Python: complex(a, b) или a + bj.
    cmath — аналог math, но принимает и возвращает complex.
    """
    print("\n" + "=" * 60)
    print("6. МОДУЛЬ CMATH")
    print("=" * 60)

    # ---------- Создание комплексного числа ----------
    z1 = 3 + 4j
    z2 = complex(3, 4)
    print(f"  z1 = {z1}, real={z1.real}, imag={z1.imag}")
    print(f"  z2 = {z2}")

    # ---------- Корни отрицательных чисел ----------
    # math.sqrt(-1) падает с ValueError.
    # cmath.sqrt(-1) возвращает 1j — мнимую единицу.
    print(f"\n  cmath.sqrt(-1) = {cmath.sqrt(-1)}")
    print(f"  cmath.sqrt(-4) = {cmath.sqrt(-4)}")

    # ---------- Полярные координаты ----------
    # phase(z) — угол (аргумент) в радианах.
    # abs(z)   — модуль (расстояние от начала координат).
    # polar(z) — (модуль, фаза) одним вызовом.
    # rect(r, phi) — обратно: complex из модуля и угла.
    print(f"\n  phase(1+1j)    = {cmath.phase(1 + 1j):.4f} рад")
    print(f"  abs(3+4j)      = {abs(3 + 4j)}")
    print(f"  polar(3+4j)    = {cmath.polar(3 + 4j)}")
    print(f"  rect(5, 0.9273)= {cmath.rect(5, 0.9273)}")

    # ---------- Степени и логарифмы ----------
    # exp(z)      — e^z.
    # log(z, base) — логарифм (по умолчанию натуральный).
    # log10(z)    — десятичный.
    # sqrt(z)     — корень.
    print(f"\n  exp(1j*π)  = {cmath.exp(1j * cmath.pi):.4f}  (формула Эйлера)")
    print(f"  log(1j)    = {cmath.log(1j):.4f}")
    print(f"  log10(100+0j) = {cmath.log10(100 + 0j)}")

    # ---------- Тригонометрия ----------
    # sin, cos, tan — работают с комплексными аргументами.
    # Результат тоже комплексный.
    print(f"\n  cmath.sin(1j) = {cmath.sin(1j):.4f}")
    print(f"  cmath.cos(1j) = {cmath.cos(1j):.4f}")

    # ---------- Проверки ----------
    # isfinite(z) — обе части конечны.
    # isinf(z)    — хотя бы одна часть бесконечна.
    # isnan(z)    — хотя бы одна часть NaN.
    print(f"\n  isfinite(1+1j) = {cmath.isfinite(1 + 1j)}")
    print(f"  isinf(complex(math.inf, 0)) = {cmath.isinf(complex(math.inf, 0))}")

    # ---------- Константы ----------
    # cmath.pi, cmath.e, cmath.tau, cmath.inf, cmath.nan
    # (плюс infj, nanj — чисто мнимые).
    print(f"\n  cmath.pi = {cmath.pi:.6f}")
    print(f"  cmath.e  = {cmath.e:.6f}")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================
def main() -> None:
    """
    Прогоняет все демонстрации подряд.
    """
    demo_math()
    demo_statistics()
    demo_decimal()
    demo_fractions()
    demo_random()
    demo_cmath()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
