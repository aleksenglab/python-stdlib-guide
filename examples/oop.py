# -*- coding: utf-8 -*-
import sys
import gc
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from functools import total_ordering, cached_property
from typing import Protocol, runtime_checkable
import weakref


def section_01_basic() -> None:
    """
    КЛАСС — шаблон (чертёж) для создания объектов.
    ОБЪЕКТ (экземпляр) — конкретная сущность, созданная по шаблону.

    class — ключевое слово для объявления класса.
    self — ссылка на конкретный экземпляр внутри методов.

    ВАЖНО: атрибуты класса сами по себе НЕ являются
    «атрибутами экземпляра». Они общие для всех экземпляров,
    пока не переопределены.
    """
    print("\n" + "=" * 60)
    print("1. КЛАСС И ОБЪЕКТ")
    print("=" * 60)

    # Простейший класс.
    # Имя класса — PascalCase (соглашение).
    class Dog:
        """Собака."""

        # Атрибут КЛАССА — общий для всех экземпляров.
        species = "Canis familiaris"

        # __init__ — конструктор, вызывается при создании.
        def __init__(self, name: str, age: int) -> None:
            # self.name, self.age — атрибуты ЭКЗЕМПЛЯРА.
            # Они у каждого свои.
            self.name = name
            self.age = age

        # Метод — обычная функция, первый параметр self.
        def bark(self) -> str:
            return f"{self.name}: Гав!"

    # Создание объекта (экземпляра).
    # Автоматически вызывается __init__(self, name, age).
    dog1 = Dog("Рекс", 3)
    dog2 = Dog("Шарик", 5)

    print(f"  dog1.name = {dog1.name!r}, dog1.age = {dog1.age}")
    print(f"  dog2.name = {dog2.name!r}, dog2.age = {dog2.age}")
    print(f"  dog1.bark() = {dog1.bark()!r}")

    # Атрибут класса — общий.
    print(f"\n  Dog.species = {Dog.species!r}")
    print(f"  dog1.species = {dog1.species!r}")
    print(f"  dog2.species = {dog2.species!r}")

    # ВАЖНО: dog1.species читается из КЛАССА, а не из экземпляра.
    # Если присвоить dog1.species = ..., создастся атрибут экземпляра,
    # а класс останется прежним.
    dog1.species = "custom"
    print(f"\n  после dog1.species = 'custom':")
    print(f"    dog1.species = {dog1.species!r}  (свой)")
    print(f"    dog2.species = {dog2.species!r}  (из класса)")
    print(f"    Dog.species  = {Dog.species!r}  (не изменился!)")

    # type() и isinstance() — понять, к какому классу относится объект.
    print(f"\n  type(dog1) = {type(dog1).__name__}")
    print(f"  isinstance(dog1, Dog) = {isinstance(dog1, Dog)}")
    print(f"  isinstance(dog1, object) = {isinstance(dog1, object)}  (все — object)")


# =====================================================================
# 2. __init__ И __new__ (КОНСТРУКТОРЫ)
# =====================================================================
def section_02_constructors() -> None:
    """
    __new__(cls, ...) — создаёт «сырой» объект (отвечает за выделение
                        памяти).
    __init__(self, ...) — инициализирует уже созданный объект.

    В 99% случаев вам нужен только __init__.
    __new__ нужен для:
      - Наследования от неизменяемых типов (int, str, tuple).
      - Синглтона.
      - Возврата другого типа из конструктора.
    """
    print("\n" + "=" * 60)
    print("2. __init__ И __new__")
    print("=" * 60)

    # ---------- Обычный __init__ ----------
    class Point:
        def __init__(self, x: int, y: int) -> None:
            print(f"  [Point.__init__] self={id(self)}")
            self.x = x
            self.y = y

        def __repr__(self) -> str:
            return f"Point({self.x}, {self.y})"

    print("  Создаём Point(3, 4):")
    p = Point(3, 4)
    print(f"  результат: {p!r}")

    # ---------- __new__ ----------
    # __new__ — classmethod по факту (получает cls, не self).
    # Возвращает новый экземпляр.
    # Если вернуть НЕ экземпляр этого класса — __init__ не вызовется!
    class Custom:
        def __new__(cls, *args, **kwargs):
            print(f"  [Custom.__new__] cls={cls.__name__}, args={args}")
            instance = super().__new__(cls)
            return instance

        def __init__(self, value: int) -> None:
            print(f"  [Custom.__init__] value={value}")
            self.value = value

    print("\n  Создаём Custom(42):")
    c = Custom(42)
    print(f"  c.value = {c.value}")

    # ---------- __new__ для неизменяемых типов ----------
    # Наследуемся от tuple — нужно переопределить __new__,
    # потому что tuple нельзя «изменить» после создания (__init__ не работает).
    class PositiveTuple(tuple):
        """Кортеж, который принимает только положительные числа."""

        def __new__(cls, items):
            for x in items:
                if x < 0:
                    raise ValueError(f"отрицательное: {x}")
            # super().__new__(cls, items) — создаём кортеж из items.
            return super().__new__(cls, items)

    pt = PositiveTuple([1, 2, 3])
    print(f"\n  PositiveTuple([1,2,3]) = {pt}")
    try:
        PositiveTuple([1, -2, 3])
    except ValueError as exc:
        print(f"  PositiveTuple([1,-2,3]) → {exc}")

    # ---------- Синглтон через __new__ ----------
    # Классический паттерн: только ОДИН экземпляр на всю программу.
    class Singleton:
        _instance = None

        def __new__(cls):
            if cls._instance is None:
                cls._instance = super().__new__(cls)
            return cls._instance

    s1 = Singleton()
    s2 = Singleton()
    print(f"\n  Singleton: s1 is s2? {s1 is s2}  (тот же объект)")


# =====================================================================
# 3. АТРИБУТЫ ЭКЗЕМПЛЯРА VS АТРИБУТЫ КЛАССА
# =====================================================================
def section_03_attributes() -> None:
    """
    Атрибуты КЛАССА:
      - определены в теле класса;
      - ОБЩИЕ для всех экземпляров;
      - используются для констант, счётчиков, настроек.

    Атрибуты ЭКЗЕМПЛЯРА:
      - обычно создаются в __init__;
      - СВОИ у каждого экземпляра.

    Правило чтения: Python сначала ищет атрибут в __dict__ ЭКЗЕМПЛЯРА,
    затем в классе (и его предках).
    """
    print("\n" + "=" * 60)
    print("3. АТРИБУТЫ КЛАССА И ЭКЗЕМПЛЯРА")
    print("=" * 60)

    class Counter:
        # Атрибут класса.
        total = 0
        MAX_VALUE = 100   # константа (по соглашению — ЗАГЛАВНЫМИ)

        def __init__(self) -> None:
            # Атрибут экземпляра.
            self.value = 0
            # Изменяем атрибут КЛАССА через класс (не через self!).
            Counter.total += 1

        def increment(self) -> None:
            self.value += 1

    c1 = Counter()
    c2 = Counter()
    c3 = Counter()

    # total — общий счётчик созданных экземпляров.
    print(f"  Counter.total = {Counter.total}")
    print(f"  c1.total      = {c1.total}")

    # value — у каждого свой.
    c1.increment()
    c1.increment()
    c2.increment()
    print(f"  c1.value = {c1.value}, c2.value = {c2.value}, c3.value = {c3.value}")

    # ---------- __dict__ — «внутренности» объекта ----------
    # У каждого объекта есть __dict__ со своими атрибутами.
    print(f"\n  c1.__dict__ = {c1.__dict__}")
    print(f"  Counter.__dict__ содержит: {[k for k in Counter.__dict__ if not k.startswith('__')]}")

    # ---------- Динамическое добавление атрибутов ----------
    # В Python можно добавить атрибут любому экземпляру.
    c1.new_attr = "добавлено на лету"
    print(f"\n  c1.new_attr = {c1.new_attr!r}")
    # У c2 этого атрибута нет.
    print(f"  hasattr(c2, 'new_attr') = {hasattr(c2, 'new_attr')}")

    # ---------- getattr / setattr / hasattr / delattr ----------
    print(f"\n  getattr(c1, 'value')        = {getattr(c1, 'value')}")
    print(f"  getattr(c2, 'nope', '—')    = {getattr(c2, 'nope', '—')!r}")
    setattr(c2, 'value', 42)
    print(f"  после setattr(c2,'value',42): c2.value={c2.value}")
    print(f"  hasattr(c2, 'value')        = {hasattr(c2, 'value')}")
    delattr(c1, 'new_attr')
    print(f"  после delattr(c1,'new_attr'): hasattr={hasattr(c1, 'new_attr')}")


# =====================================================================
# 4. МЕТОДЫ ЭКЗЕМПЛЯРА (SELF)
# =====================================================================
def section_04_instance_methods() -> None:
    """
    Методы экземпляра — обычные функции внутри класса.
    Первый параметр — self (ссылка на экземпляр).

    При вызове obj.method(arg) Python неявно передаёт obj первым
    аргументом: Class.method(obj, arg).
    """
    print("\n" + "=" * 60)
    print("4. МЕТОДЫ ЭКЗЕМПЛЯРА (SELF)")
    print("=" * 60)

    class BankAccount:
        def __init__(self, owner: str, balance: float = 0.0) -> None:
            self.owner = owner
            self.balance = balance

        def deposit(self, amount: float) -> None:
            """Пополнить счёт."""
            if amount <= 0:
                raise ValueError("сумма должна быть положительной")
            self.balance += amount

        def withdraw(self, amount: float) -> None:
            """Снять со счёта."""
            if amount > self.balance:
                raise ValueError("недостаточно средств")
            self.balance -= amount

        def get_info(self) -> str:
            return f"{self.owner}: {self.balance:.2f}"

    acc = BankAccount("Иван", 100)
    acc.deposit(50)
    acc.withdraw(30)
    print(f"  {acc.get_info()}")

    # Эквивалентный вызов через класс — self передаётся явно.
    BankAccount.deposit(acc, 10)
    print(f"  после явного вызова: {acc.get_info()}")

    # ---------- Ссылка на метод как на объект ----------
    # acc.deposit — это bound method (метод, привязанный к экземпляру).
    method = acc.deposit
    method(5)   # эквивалентно acc.deposit(5)
    print(f"  после сохранённого метода: {acc.get_info()}")

    # Проверка типа:
    print(f"  type(acc.deposit) = {type(acc.deposit).__name__}")
    print(f"  acc.deposit.__self__ is acc? {acc.deposit.__self__ is acc}")


# =====================================================================
# 5. @CLASSMETHOD — МЕТОДЫ КЛАССА
# =====================================================================
def section_05_classmethod() -> None:
    """
    @classmethod — метод, который получает КЛАСС (cls), а не экземпляр.
    Первый параметр — cls (не self).

    ЗАЧЕМ:
      - Альтернативные конструкторы: from_string(), from_file(), from_dict().
      - Работа с атрибутами класса (счётчики, реестры).
      - Фабричные методы, возвращающие экземпляр.
      - Наследуется и работает с подклассами (cls = подкласс).

    ВЫЗЫВАЕТСЯ: и через класс (Cls.method()), и через экземпляр
    (obj.method()) — но cls всегда будет КЛАСС, не экземпляр.
    """
    print("\n" + "=" * 60)
    print("5. @CLASSMETHOD")
    print("=" * 60)

    class Date:
        def __init__(self, year: int, month: int, day: int) -> None:
            self.year = year
            self.month = month
            self.day = day

        def __repr__(self) -> str:
            return f"Date({self.year}, {self.month}, {self.day})"

        # Альтернативный конструктор: из строки "2026-12-15".
        @classmethod
        def from_string(cls, s: str) -> "Date":
            """Создать Date из строки ISO."""
            year, month, day = map(int, s.split("-"))
            # cls — это сам класс Date (или подкласс, если вызван через него).
            # Возвращаем экземпляр через cls(...), а не Date(...).
            return cls(year, month, day)

        # Альтернативный конструктор: сегодняшняя дата.
        @classmethod
        def today(cls) -> "Date":
            import datetime
            now = datetime.date.today()
            return cls(now.year, now.month, now.day)

    d1 = Date(2026, 12, 15)
    d2 = Date.from_string("2026-12-15")
    d3 = Date.today()

    print(f"  d1 (обычный)        = {d1!r}")
    print(f"  d2 (from_string)    = {d2!r}")
    print(f"  d3 (today)          = {d3!r}")

    # ---------- Наследование и @classmethod ----------
    # Важное свойство: cls передаётся как ФАКТИЧЕСКИЙ класс,
    # через который вызван метод. Это позволяет наследовать фабрики.
    class FancyDate(Date):
        """Украшенная дата."""

        def __repr__(self) -> str:
            return f"FancyDate({self.year}, {self.month}, {self.day})"

    # Вызов через подкласс → cls = FancyDate.
    fd = FancyDate.from_string("2026-12-15")
    print(f"\n  FancyDate.from_string → {fd!r}")
    print(f"  type(fd) = {type(fd).__name__}")


# =====================================================================
# 6. @STATICMETHOD — СТАТИЧЕСКИЕ МЕТОДЫ
# =====================================================================
def section_06_staticmethod() -> None:
    """
    @staticmethod — метод БЕЗ доступа ни к self, ни к cls.
    Обычная функция, живущая в пространстве имён класса.

    ЗАЧЕМ:
      - Логически относится к классу, но не использует его состояние.
      - Утилитарные функции, связанные с классом по смыслу.
      - Помогает организовать код (вместо свободных функций).

    ВЫЗЫВАЕТСЯ: Cls.method() или obj.method() — одинаково.
    НЕ получает ни self, ни cls.
    """
    print("\n" + "=" * 60)
    print("6. @STATICMETHOD")
    print("=" * 60)

    class MathUtils:
        """Утилитарные математические функции."""

        @staticmethod
        def is_even(n: int) -> bool:
            """Чётное ли число. Не зависит от состояния класса."""
            return n % 2 == 0

        @staticmethod
        def clamp(value: float, lo: float, hi: float) -> float:
            """Ограничить значение диапазоном [lo, hi]."""
            return max(lo, min(hi, value))

    print(f"  MathUtils.is_even(4)   = {MathUtils.is_even(4)}")
    print(f"  MathUtils.is_even(3)   = {MathUtils.is_even(3)}")
    print(f"  MathUtils.clamp(150, 0, 100) = {MathUtils.clamp(150, 0, 100)}")

    # Через экземпляр — работает так же.
    mu = MathUtils()
    print(f"  mu.is_even(4)          = {mu.is_even(4)}")

    # ---------- Сравнение: @classmethod vs @staticmethod ----------
    # classmethod  — получает cls (класс).
    # staticmethod — НИЧЕГО не получает (просто функция).
    # обычный метод — получает self (экземпляр).

    class Demo:
        class_attr = "это атрибут класса"

        def instance_method(self):
            return f"instance: {self}"

        @classmethod
        def class_method(cls):
            # Можно обращаться к атрибутам класса через cls.
            return f"class: {cls.__name__}, attr={cls.class_attr}"

        @staticmethod
        def static_method():
            # НЕЛЬЗЯ обратиться ни к self, ни к cls.
            return "static: без контекста"

    d = Demo()
    print(f"\n  d.instance_method() = {d.instance_method()!r}")
    print(f"  Demo.class_method() = {Demo.class_method()!r}")
    print(f"  d.class_method()    = {d.class_method()!r}  (cls=Demo, не d)")
    print(f"  Demo.static_method()= {Demo.static_method()!r}")
    print(f"  d.static_method()   = {d.static_method()!r}")


# =====================================================================
# 7. @PROPERTY — СВОЙСТВА (GETTER, SETTER, DELETER)
# =====================================================================
def section_07_property() -> None:
    """
    @property — превращает метод в «атрибут» с контролем доступа.

    ЗАЧЕМ:
      - Валидация при присвоении (setter).
      - Вычисляемые свойства (getter без хранения).
      - Скрыть внутреннее представление ( encapsulated).
      - Сохранить обратную совместимость: раньше был атрибут,
        теперь нужно добавить проверку — @property позволяет это
        сделать без изменения API.

    Синтаксис: @property (getter), @x.setter, @x.deleter.
    """
    print("\n" + "=" * 60)
    print("7. @PROPERTY")
    print("=" * 60)

    class Temperature:
        """Температура с хранением в градусах Цельсия."""

        def __init__(self, celsius: float = 0.0) -> None:
            # Внутреннее хранилище — «приватное» (с _).
            self._celsius = celsius

        # ---------- getter ----------
        # @property делает метод «читаемым как атрибут».
        # При обращении temp.celsius Python вызовет этот метод.
        @property
        def celsius(self) -> float:
            """Температура в °C."""
            return self._celsius

        # ---------- setter ----------
        # @celsius.setter — определяет поведение при присваивании.
        # Имя метода должно совпадать с именем свойства.
        @celsius.setter
        def celsius(self, value: float) -> None:
            """Установить температуру с валидацией."""
            if value < -273.15:
                raise ValueError(f"ниже абсолютного нуля: {value}")
            self._celsius = value

        # ---------- deleter ----------
        # @celsius.deleter — что делать при `del temp.celsius`.
        @celsius.deleter
        def celsius(self) -> None:
            print("    [сброшено в 0]")
            self._celsius = 0.0

        # ---------- вычисляемое свойство (без setter) ----------
        # Только для чтения — как «производный атрибут».
        @property
        def fahrenheit(self) -> float:
            """°F вычисляется на лету, не хранится."""
            return self._celsius * 9 / 5 + 32

    t = Temperature(25)
    print(f"  t.celsius    = {t.celsius}  (getter)")
    print(f"  t.fahrenheit = {t.fahrenheit}  (вычисляется)")

    # Присваивание — вызывает setter с валидацией.
    t.celsius = 30
    print(f"  t.celsius = 30 → {t.celsius}")

    # Валидация работает:
    try:
        t.celsius = -300
    except ValueError as exc:
        print(f"  t.celsius = -300 → {exc}")

    # Попытка присвоить fahrenheit → AttributeError (нет setter'а).
    try:
        t.fahrenheit = 100
    except AttributeError as exc:
        print(f"  t.fahrenheit = 100 → {type(exc).__name__}: {exc}")

    # Удаление — вызывает deleter.
    del t.celsius
    print(f"  после del t.celsius: {t.celsius}")

    # ---------- @cached_property ----------
    # cached_property (из functools) — как @property, но результат
    # кешируется ПОСЛЕ первого обращения. Экономит время на дорогих
    # вычислениях.
    class Data:
        def __init__(self) -> None:
            self._compute_count = 0

        @cached_property
        def expensive(self) -> int:
            print("    [вычисление expensive...]")
            self._compute_count += 1
            return sum(range(100_000))

    d = Data()
    print("\n  cached_property:")
    print(f"  первое обращение: {d.expensive}")
    print(f"  второе обращение: {d.expensive}  (кеш)")
    print(f"  вычислений: {d._compute_count}")


# =====================================================================
# 8. ИНКАПСУЛЯЦИЯ: PUBLIC / _PROTECTED / __PRIVATE
# =====================================================================
def section_08_encapsulation() -> None:
    """
    В Python НЕТ «настоящих» private-полей как в Java/C++.
    Вместо этого — СОГЛАШЕНИЯ об именовании:

      name      — public: «можно снаружи».
      _name     — protected: «внутри класса и подклассов»
                  (но технически доступно снаружи).
      __name    — private: name mangling (см. следующий раздел).
                  Технически доступно через _ClassName__name,
                  но это считается нарушением.

    ИДИОМАТИКА: не боритесь с «обходом» — если пользователю
    нужно, пусть получит. Главное — явно показывайте,
    что внутреннее.
    """
    print("\n" + "=" * 60)
    print("8. ИНКАПСУЛЯЦИЯ")
    print("=" * 60)

    class BankAccount:
        def __init__(self, owner: str, balance: float) -> None:
            self.owner = owner                  # public
            self._internal_id = id(self)        # protected (соглашение)
            self.__balance = balance            # private (name mangling)

        def deposit(self, amount: float) -> None:
            if amount <= 0:
                raise ValueError("сумма > 0")
            self.__balance += amount

        def get_balance(self) -> float:
            """Публичный доступ к балансу."""
            return self.__balance

        # getter через @property — более питоновский способ.
        @property
        def balance(self) -> float:
            return self.__balance

    acc = BankAccount("Иван", 100)

    print(f"  public:    acc.owner = {acc.owner!r}")
    print(f"  protected: acc._internal_id = {acc._internal_id}")
    # Правило: _internal_id — «не трогайте снаружи».

    # Private-атрибут НЕДОСТУПЕН по прямому имени.
    try:
        _ = acc.__balance
    except AttributeError as exc:
        print(f"  acc.__balance → {type(exc).__name__}: {exc}")

    # ---------- Но name mangling позволяет доступ ----------
    # Python «искажает» имя: __balance → _BankAccount__balance.
    print(f"  обход: acc._BankAccount__balance = {acc._BankAccount__balance}")

    # Правильный способ доступа — через публичный API.
    print(f"  правильный: acc.balance = {acc.balance}")
    print(f"  через метод: acc.get_balance() = {acc.get_balance()}")

    acc.deposit(50)
    print(f"  после deposit(50): {acc.balance}")


# =====================================================================
# 9. NAME MANGLING (ИСКАЖЕНИЕ ИМЁН)
# =====================================================================
def section_09_name_mangling() -> None:
    """
    NAME MANGLING — Python автоматически переименовывает
    атрибуты с двумя подчёркиваниями (__name) в _ClassName__name.

    ЗАЧЕМ:
      - Избежать конфликтов имён при наследовании.
      - Защитить «приватные» атрибуты от случайного переопределения
        в подклассах.

    ВАЖНО: это НЕ настоящая приватность. Это про пространство имён.

    ИСКЛЮЧЕНИЯ (не искажаются):
      - __dunder__ (двойные с обеих сторон) — магические методы.
      - Атрибуты с одним подчёркиванием — _name.
    """
    print("\n" + "=" * 60)
    print("9. NAME MANGLING")
    print("=" * 60)

    class Parent:
        def __init__(self) -> None:
            self.public = "public"
            self._protected = "protected"
            self.__private = "private у Parent"     # → _Parent__private

        def get_private(self) -> str:
            return self.__private

    class Child(Parent):
        def __init__(self) -> None:
            super().__init__()
            # В подклассе __private — ДРУГОЕ имя (своё).
            # Оно исказится в _Child__private, а не в _Parent__private.
            self.__private = "private у Child"

        def get_parent_private(self) -> str:
            # Обращаемся к «родительскому» приватному через mangled имя.
            return self._Parent__private

    c = Child()

    print(f"  public     = {c.public!r}")
    print(f"  _protected = {c._protected!r}")
    print(f"  get_private() (родительский) = {c.get_private()!r}")
    print(f"  get_parent_private()          = {c.get_parent_private()!r}")

    # Внутренние имена (mangled):
    print(f"\n  c._Parent__private = {c._Parent__private!r}")
    print(f"  c._Child__private  = {c._Child__private!r}")

    # Видно в __dict__:
    print(f"\n  c.__dict__ = {c.__dict__}")

    # ---------- __dunder__ НЕ искажается ----------
    class Magic:
        __custom__ = "это НЕ будет mangled"

    print(f"\n  Magic.__custom__ = {Magic.__custom__!r}  (без искажения)")

    # ---------- Зачем это нужно на практике ----------
    # Представьте, что класс Parent имеет внутреннее поле __state,
    # а подкласс тоже хочет своё __state. Без mangling они бы
    # конфликтовали. С mangling — у каждого своё.
    # Дополнительно: если Parent.__method вызывает self.__helper(),
    # а Child переопределил __helper — Parent всё равно вызовет
    # СВОЙ _Parent__helper, а не Child'ов.
    print("\n  Назначение: избежать конфликтов имён в иерархии.")


# =====================================================================
# 10. НАСЛЕДОВАНИЕ: ОДИНОЧНОЕ
# =====================================================================
def section_10_single_inheritance() -> None:
    """
    НАСЛЕДОВАНИЕ — один класс (дочерний) получает атрибуты
    и методы другого (родительского).

    class Child(Parent): ...

    Отношение «is-a»: Child ЯВЛЯЕТСЯ Parent.
    Наследуйте только при таком отношении (иначе — композиция, см. раздел 16).
    """
    print("\n" + "=" * 60)
    print("10. НАСЛЕДОВАНИЕ: ОДИНОЧНОЕ")
    print("=" * 60)

    class Animal:
        """Базовый класс."""

        def __init__(self, name: str) -> None:
            self.name = name

        def speak(self) -> str:
            return "..."

        def __repr__(self) -> str:
            return f"{type(self).__name__}({self.name!r})"

    class Dog(Animal):
        """Собака — наследник Animal."""

        # Метод speak переопределяется.
        def speak(self) -> str:
            return f"{self.name}: Гав!"

        # Новый метод, которого не было у Animal.
        def fetch(self) -> str:
            return f"{self.name} приносит мяч"

    class Cat(Animal):
        def speak(self) -> str:
            return f"{self.name}: Мяу!"

    dog = Dog("Рекс")
    cat = Cat("Барсик")
    animal = Animal("Аноним")

    print(f"  dog.speak()    = {dog.speak()!r}")
    print(f"  cat.speak()    = {cat.speak()!r}")
    print(f"  animal.speak() = {animal.speak()!r}")

    # Унаследованные методы и атрибуты:
    print(f"  dog.name = {dog.name!r}  (из Animal)")
    print(f"  dog.fetch() = {dog.fetch()!r}  (собственный)")

    # Проверки:
    print(f"\n  isinstance(dog, Dog)?    {isinstance(dog, Dog)}")
    print(f"  isinstance(dog, Animal)? {isinstance(dog, Animal)}  (наследник)")
    print(f"  isinstance(cat, Dog)?    {isinstance(cat, Dog)}")

    # issubclass — проверка на уровне классов:
    print(f"  issubclass(Dog, Animal)? {issubclass(Dog, Animal)}")

    # MRO (Method Resolution Order) — порядок поиска методов.
    # Об этом подробнее в разделе 13.
    print(f"  Dog.__mro__ = {[c.__name__ for c in Dog.__mro__]}")


# =====================================================================
# 11. SUPER() — ВЫЗОВ РОДИТЕЛЯ
# =====================================================================
def section_11_super() -> None:
    """
    super() — вызов методов родительского класса.

    ЗАЧЕМ:
      - Не дублировать код: расширить метод родителя,
        а не переписать его целиком.
      - Правильно работать с множественным наследованием
        (следует MRO).

    ГДЕ ИСПОЛЬЗОВАТЬ:
      - В __init__ — почти всегда: super().__init__(...) инициализирует
        родителя, потом добавляем своё.
      - В переопределённых методах, если хотим использовать
        логику родителя.
    """
    print("\n" + "=" * 60)
    print("11. SUPER() — ВЫЗОВ РОДИТЕЛЯ")
    print("=" * 60)

    class Animal:
        def __init__(self, name: str) -> None:
            self.name = name
            print(f"    [Animal.__init__({name!r})]")

        def speak(self) -> str:
            return "..."

    class Dog(Animal):
        def __init__(self, name: str, breed: str) -> None:
            # Вызываем родительский __init__, чтобы установить name.
            super().__init__(name)
            # Добавляем своё.
            self.breed = breed
            print(f"    [Dog.__init__: breed={breed!r}]")

        def speak(self) -> str:
            # Расширяем родительский метод, а не переписываем.
            parent_speak = super().speak()
            return f"{self.name} ({self.breed}): Гав! (родитель: {parent_speak})"

    print("  Создаём Dog('Рекс', 'овчарка'):")
    dog = Dog("Рекс", "овчарка")

    print(f"\n  dog.speak() = {dog.speak()!r}")
    print(f"  dog.name  = {dog.name!r}  (установлен родителем)")
    print(f"  dog.breed = {dog.breed!r}  (установлен наследником)")

    # ---------- super() без аргументов ----------
    # В Python 3 super() автоматически определяет класс и экземпляр.
    # В Python 2 был синтаксис super(Dog, self) — устарел.

    # ---------- super() в методах, не только __init__ ----------
    class Logger:
        def log(self, msg: str) -> None:
            print(f"    [LOG] {msg}")

    class TimestampLogger(Logger):
        def log(self, msg: str) -> None:
            # Сначала вызываем родителя, потом своё.
            super().log(msg)
            print(f"    [TS] {msg} (доп. действие)")

    tl = TimestampLogger()
    print("\n  TimestampLogger.log('привет'):")
    tl.log("привет")


# =====================================================================
# 12. ПЕРЕОПРЕДЕЛЕНИЕ МЕТОДОВ (OVERRIDE)
# =====================================================================
def section_12_override() -> None:
    """
    OVERRIDE (переопределение) — подкласс определяет метод
    с тем же именем, что у родителя. При вызове у экземпляра
    подкласса используется версия подкласса.

    В отличие от перегрузки (overload) — Python её не поддерживает
    для функций (только для операторов через магические методы).
    """
    print("\n" + "=" * 60)
    print("12. ПЕРЕОПРЕДЕЛЕНИЕ МЕТОДОВ")
    print("=" * 60)

    class Shape:
        def area(self) -> float:
            raise NotImplementedError("подклассы должны реализовать area()")

        def describe(self) -> str:
            return f"Фигура с площадью {self.area():.2f}"

    class Rectangle(Shape):
        def __init__(self, width: float, height: float) -> None:
            self.width = width
            self.height = height

        def area(self) -> float:
            return self.width * self.height

    class Circle(Shape):
        def __init__(self, radius: float) -> None:
            self.radius = radius

        def area(self) -> float:
            import math
            return math.pi * self.radius ** 2

    rect = Rectangle(3, 4)
    circle = Circle(5)

    print(f"  rect.area() = {rect.area():.2f}")
    print(f"  circle.area() = {circle.area():.2f}")
    print(f"  rect.describe() = {rect.describe()!r}")
    print(f"  circle.describe() = {circle.describe()!r}")

    # Вызов через базовый класс:
    # Полиморфизм — работает с любым наследником Shape.
    shapes = [rect, circle]
    total = sum(s.area() for s in shapes)
    print(f"  сумма площадей: {total:.2f}")

    # ---------- NotImplementedError vs NotImplemented ----------
    # NotImplementedError — исключение: «метод не реализован».
    # NotImplemented — специальное значение для бинарных операторов
    # (например, __eq__): «я не умею сравнивать с этим типом,
    # попробуй другой операнд».
    print("\n  Shape.area() базового класса бросает NotImplementedError.")
    print("  NotImplemented (без Error) — другое: для операторов.")


# =====================================================================
# 13. МНОЖЕСТВЕННОЕ НАСЛЕДОВАНИЕ И MRO
# =====================================================================
def section_13_multiple_inheritance() -> None:
    """
    МНОЖЕСТВЕННОЕ НАСЛЕДОВАНИЕ — класс может наследовать
    от НЕСКОЛЬКИХ родителей.

    MRO (Method Resolution Order) — порядок, в котором Python
    ищет методы в иерархии.

    Алгоритм MRO (C3 Linearization):
      - Python перебирает классы в определённом порядке.
      - Для класса C: сначала C, потом родители в порядке объявления,
        потом их родители, и т.д.
      - Порядок можно посмотреть: Cls.__mro__ или Cls.mro().

    ПРАВИЛО: super() следует MRO, а не просто «вызывает родителя».
    Это важно при ромбовидном наследовании.
    """
    print("\n" + "=" * 60)
    print("13. МНОЖЕСТВЕННОЕ НАСЛЕДОВАНИЕ И MRO")
    print("=" * 60)

    # ---------- Простое множественное наследование ----------
    class A:
        def method(self) -> str:
            return "A.method"

    class B:
        def method(self) -> str:
            return "B.method"

    class C(A, B):    # родители в порядке A, B
        pass

    c = C()
    # Поиск: сначала C (нет method), потом A (есть) → A.method.
    print(f"  class C(A, B): c.method() = {c.method()!r}  (из A — первого родителя)")
    print(f"  C.__mro__ = {[cls.__name__ for cls in C.__mro__]}")

    # ---------- Ромбовидное наследование (diamond problem) ----------
    # Классическая проблема: два родителя имеют общего предка.
    # Без MRO было бы неясно, чей метод вызывать.
    # MRO решает это: каждый класс посещается РОВНО ОДИН РАЗ.
    class Base:
        def hello(self) -> str:
            return "Base.hello"

    class Left(Base):
        def hello(self) -> str:
            # super() из Left пойдёт по MRO: следующий после Left — Base.
            return f"Left → {super().hello()}"

    class Right(Base):
        def hello(self) -> str:
            return f"Right → {super().hello()}"

    class Diamond(Left, Right):
        def hello(self) -> str:
            return f"Diamond → {super().hello()}"

    d = Diamond()
    print(f"\n  Diamond MRO: {[cls.__name__ for cls in Diamond.__mro__]}")
    print(f"  d.hello() = {d.hello()!r}")

    # Разбор:
    # MRO: Diamond → Left → Right → Base → object.
    # 1. Diamond.hello вызывает super().hello() → следующий по MRO = Left.
    # 2. Left.hello вызывает super().hello() → следующий = Right.
    # 3. Right.hello вызывает super().hello() → следующий = Base.
    # 4. Base.hello возвращает "Base.hello".
    # 5. Всё разворачивается обратно.

    # ---------- Порядок родителей ВАЖЕН ----------
    # Если поменять порядок (Right, Left) — MRO изменится.
    class Diamond2(Right, Left):
        def hello(self) -> str:
            return f"Diamond2 → {super().hello()}"

    d2 = Diamond2()
    print(f"\n  Diamond2 MRO: {[cls.__name__ for cls in Diamond2.__mro__]}")
    print(f"  d2.hello() = {d2.hello()!r}")

    # ---------- Согласованное использование super() ----------
    # Для корректной работы множественного наследования ВСЕ классы
    # в иерархии должны использовать super() — тогда MRO пройдёт
    # по всем один раз. Если кто-то вызывает Base.method() напрямую,
    # MRO нарушится (метод вызовется несколько раз).
    print("\n  Правило: используйте super() во всех классах иерархии.")


# =====================================================================
# 14. ПОЛИМОРФИЗМ
# =====================================================================
def section_14_polymorphism() -> None:
    """
    ПОЛИМОРФИЗМ — «много форм»: один и тот же интерфейс
    (вызов метода), но разное поведение у разных классов.

    В Python — «утиная типизация» (duck typing):
    если объект имеет нужные методы — неважно, какого он класса.

    Классический пример: все фигуры имеют метод area(),
    но реализуют его по-разному.
    """
    print("\n" + "=" * 60)
    print("14. ПОЛИМОРФИЗМ")
    print("=" * 60)

    class Shape:
        def area(self) -> float:
            raise NotImplementedError

    class Rectangle(Shape):
        def __init__(self, w: float, h: float) -> None:
            self.w, self.h = w, h

        def area(self) -> float:
            return self.w * self.h

    class Circle(Shape):
        def __init__(self, r: float) -> None:
            self.r = r

        def area(self) -> float:
            import math
            return math.pi * self.r ** 2

    class Triangle(Shape):
        def __init__(self, base: float, height: float) -> None:
            self.base, self.height = base, height

        def area(self) -> float:
            return self.base * self.height / 2

    # Полиморфный вызов — не важно, какой конкретно класс.
    shapes = [Rectangle(3, 4), Circle(5), Triangle(6, 8)]
    print("  Площади фигур:")
    for shape in shapes:
        # У каждого свой area() — вызывается «правильный».
        print(f"    {type(shape).__name__:10} area={shape.area():.2f}")

    total = sum(s.area() for s in shapes)
    print(f"  итого: {total:.2f}")

    # ---------- Утиная типизация ----------
    # Мы НЕ требуем наследования от Shape — достаточно метода area().
    class Custom:
        """Не наследник Shape, но имеет area()."""
        def area(self) -> float:
            return 42.0

    custom = Custom()
    # Работает, потому что есть метод area().
    print(f"\n  duck typing: Custom().area() = {custom.area()}")

    # ---------- Полиморфизм через dunder-методы ----------
    # Операторы тоже полиморфны: len(), +, == работают по-разному
    # для разных типов — через магические методы.
    print("\n  len() полиморфен:")
    print(f"    len('hello') = {len('hello')}")
    print(f"    len([1,2,3]) = {len([1, 2, 3])}")
    print(f"    len({{'a':1}}) = {len({'a': 1})}")


# =====================================================================
# 15. АБСТРАКТНЫЕ КЛАССЫ (ABC)
# =====================================================================
def section_15_abc() -> None:
    """
    ABC (Abstract Base Classes) — «контракт» для подклассов.

    ЗАЧЕМ:
      - Обязать подклассы реализовать определённые методы.
      - Запретить создание экземпляров абстрактного класса.
      - Дать проверяемый интерфейс (isinstance работает с ABC).
      - Явно указать намерение: «этот класс — только для наследования».

    ИНСТРУМЕНТЫ:
      ABC              — базовый класс для абстрактных классов.
      @abstractmethod  — метод, ОБЯЗАТЕЛЬНЫЙ для реализации в подклассе.
    """
    print("\n" + "=" * 60)
    print("15. АБСТРАКТНЫЕ КЛАССЫ (ABC)")
    print("=" * 60)

    class Shape(ABC):
        """Абстрактная фигура. Нельзя создать экземпляр."""

        def __init__(self, name: str) -> None:
            self.name = name

        # @abstractmethod — подкласс ОБЯЗАН реализовать.
        @abstractmethod
        def area(self) -> float:
            """Площадь фигуры."""
            pass

        @abstractmethod
        def perimeter(self) -> float:
            """Периметр фигуры."""
            pass

        # Неабстрактный метод — можно наследовать как есть.
        def describe(self) -> str:
            return f"{self.name}: S={self.area():.2f}, P={self.perimeter():.2f}"

    # Попытка создать экземпляр ABC → TypeError.
    try:
        Shape("фигура")
    except TypeError as exc:
        print(f"  Shape('фигура') → {type(exc).__name__}: {exc}")

    # Подкласс должен реализовать ВСЕ абстрактные методы.
    class Rectangle(Shape):
        def __init__(self, width: float, height: float) -> None:
            super().__init__("Прямоугольник")
            self.width = width
            self.height = height

        def area(self) -> float:
            return self.width * self.height

        def perimeter(self) -> float:
            return 2 * (self.width + self.height)

    rect = Rectangle(3, 4)
    print(f"\n  rect = {rect.describe()}")

    # ---------- Неполный подкласс ----------
    # Если подкласс не реализовал все абстрактные методы —
    # создать экземпляр нельзя (тоже TypeError).
    class HalfDone(Shape):
        def area(self) -> float:
            return 0.0
        # perimeter НЕ реализован!

    try:
        HalfDone("недоделанный")
    except TypeError as exc:
        print(f"\n  HalfDone → {type(exc).__name__}: {exc}")

    # ---------- Проверка isinstance ----------
    # ABC работает с isinstance как обычный класс.
    print(f"\n  isinstance(rect, Shape) = {isinstance(rect, Shape)}")


# =====================================================================
# 16. КОМПОЗИЦИЯ VS НАСЛЕДОВАНИЕ
# =====================================================================
def section_16_composition() -> None:
    """
    НАСЛЕДОВАНИЕ (is-a): Dog IS Animal — «является».
    КОМПОЗИЦИЯ (has-a):  Car HAS Engine — «имеет».

    ПРАВИЛО: предпочитайте КОМПОЗИЦИЮ, если нет явного «is-a».
    Причины:
      - Меньше связанности.
      - Легче тестировать и подменять части.
      - Гибче (можно менять поведение на лету).
      - Избегает «взрыва» иерархий наследования.
    """
    print("\n" + "=" * 60)
    print("16. КОМПОЗИЦИЯ VS НАСЛЕДОВАНИЕ")
    print("=" * 60)

    # ---------- Плохо: наследование там, где его нет ----------
    # Классический антипаттерн: Car наследуется от Engine —
    # это НЕ is-a (Car не является Engine), а has-a.

    # ---------- Хорошо: композиция ----------
    class Engine:
        def start(self) -> str:
            return "Двигатель заведён"

        def stop(self) -> str:
            return "Двигатель заглушён"

    class Car:
        """Машина СОДЕРЖИТ двигатель (has-a)."""

        def __init__(self, model: str) -> None:
            self.model = model
            # Композиция: экземпляр Engine как атрибут.
            self.engine = Engine()

        def start(self) -> str:
            return f"{self.model}: {self.engine.start()}"

        def stop(self) -> str:
            return f"{self.model}: {self.engine.stop()}"

    car = Car("Лада")
    print(f"  car.start() = {car.start()!r}")
    print(f"  car.stop()  = {car.stop()!r}")

    # ---------- Композиция даёт гибкость ----------
    # Легко подменить двигатель на другой тип.
    class ElectricEngine:
        def start(self) -> str:
            return "Электромотор запущен (тихо)"

        def stop(self) -> str:
            return "Электромотор остановлен"

    car2 = Car("Tesla-мечта")
    car2.engine = ElectricEngine()   # подмена на лету!
    print(f"\n  car2.start() = {car2.start()!r}  (двигатель подменён)")

    # ---------- Когда наследование оправдано ----------
    # Классический пример: Animal → Dog.
    # Dog IS Animal — оправдано.
    # Или: Stream → FileStream, MemoryStream (все — потоки).
    print("\n  Используйте наследование только при строгом «is-a».")
    print("  Композиция — по умолчанию для всего остального.")


# =====================================================================
# 17. МАГИЧЕСКИЕ МЕТОДЫ: __STR__, __REPR__
# =====================================================================
def section_17_str_repr() -> None:
    """
    МАГИЧЕСКИЕ МЕТОДЫ (dunder — double underscore) — специальные
    методы, которые Python вызывает автоматически в определённых
    ситуациях.

    __str__  — «человеческое» представление: str(obj), print(obj),
               f"{obj}". Для конечного пользователя.
    __repr__ — «официальное» представление: repr(obj), в REPL.
               Для разработчика. По возможности — как создать объект.
    """
    print("\n" + "=" * 60)
    print("17. __str__ И __repr__")
    print("=" * 60)

    class Point:
        def __init__(self, x: int, y: int) -> None:
            self.x = x
            self.y = y

        # __str__ — человекочитаемое представление.
        def __str__(self) -> str:
            return f"Точка ({self.x}, {self.y})"

        # __repr__ — «официальное»: как воссоздать объект.
        def __repr__(self) -> str:
            # Классический формат: ClassName(arg1, arg2, ...)
            return f"Point({self.x}, {self.y})"

    p = Point(3, 4)

    # str() → __str__
    print(f"  str(p)  = {str(p)!r}")
    # repr() → __repr__
    print(f"  repr(p) = {repr(p)!r}")
    # print() → __str__
    print(f"  print(p) → ", end="")
    print(p)

    # f-строки и форматирование:
    print(f"  f'{{p}}'      = {f'{p}'!r}  (__str__)")
    print(f"  f'{{p!r}}'     = {f'{p!r}'!r}  (__repr__)")
    print(f"  f'{{p!s}}'     = {f'{p!s}'!r}  (__str__ явно)")

    # ---------- Что будет без __str__? ----------
    class NoStr:
        def __init__(self, x):
            self.x = x

        def __repr__(self):
            return f"NoStr({self.x})"

    ns = NoStr(5)
    # Если __str__ нет, используется __repr__.
    print(f"\n  без __str__: str(ns) = {str(ns)!r}  (взято из __repr__)")

    # ---------- Что будет без обоих? ----------
    class Plain:
        pass

    pl = Plain()
    # По умолчанию: <ClassName object at 0xADDRESS>
    print(f"  без обоих: repr(pl) = {repr(pl)}")
    print("  → по умолчанию: <ClassName object at 0xADDRESS>")

    # ---------- ВАЖНО: определяйте хотя бы __repr__ ----------
    # __repr__ используется в отладчике, консоли, ошибках, логах.
    # Без него отладка превращается в мучение.
    print("\n  Правило: ВСЕГДА определяйте __repr__.")
    print("          __str__ — если нужен «красивый» вывод.")

    # ---------- Форматирование с форматами ----------
    # Можно поддержать format() через __format__ (редко нужно).
    class Money:
        def __init__(self, amount: float) -> None:
            self.amount = amount

        def __str__(self) -> str:
            return f"{self.amount:.2f} ₽"

        def __repr__(self) -> str:
            return f"Money({self.amount!r})"

    m = Money(1234.56)
    print(f"\n  Money: str={str(m)!r}, repr={repr(m)!r}")


# =====================================================================
# 18. __EQ__, __HASH__
# =====================================================================
def section_18_eq_hash() -> None:
    """
    __eq__   — определяет ==. Принимает self и other, возвращает bool.
    __hash__ — определяет hash(). Возвращает int.

    ВАЖНО:
      - Если объект используется как КЛЮЧ dict или элемент set,
        у него должны быть __eq__ И __hash__.
      - Если определить __eq__, но не __hash__, Python автоматически
        делает __hash__ = None (объект становится нехешируемым).
      - Правило: равные объекты → одинаковый хеш.
        Обратное не обязательно: одинаковый хеш ≠ равные.

    ПО УМОЛЧАНИЮ:
      - __eq__ сравнивает по идентичности (is).
      - __hash__ — по id.
    """
    print("\n" + "=" * 60)
    print("18. __EQ__ И __HASH__")
    print("=" * 60)

    class Point:
        def __init__(self, x: int, y: int) -> None:
            self.x = x
            self.y = y

        def __eq__(self, other: object) -> bool:
            if not isinstance(other, Point):
                # Возвращаем NotImplemented — «я не умею сравнивать
                # с этим типом». Python попробует other.__eq__.
                return NotImplemented
            return (self.x, self.y) == (other.x, other.y)

        def __hash__(self) -> int:
            # Хеш должен быть построен по тем же полям, что и __eq__.
            # tuple хеширует свои элементы — удобно.
            return hash((self.x, self.y))

        def __repr__(self) -> str:
            return f"Point({self.x}, {self.y})"

    p1 = Point(3, 4)
    p2 = Point(3, 4)
    p3 = Point(5, 6)

    print(f"  p1 = {p1!r}, p2 = {p2!r}, p3 = {p3!r}")
    print(f"  p1 == p2? {p1 == p2}  (равные значения)")
    print(f"  p1 is p2? {p1 is p2}  (разные объекты)")
    print(f"  p1 == p3? {p1 == p3}")
    print(f"  hash(p1) == hash(p2)? {hash(p1) == hash(p2)}")

    # Благодаря __hash__ Point можно использовать как ключ dict.
    d = {p1: "первая точка", p3: "третья"}
    print(f"\n  dict с Point-ключами: p1 → {d[p1]!r}")

    # ---------- Ловушка: define __eq__ без __hash__ ----------
    class Broken:
        def __init__(self, v):
            self.v = v
        def __eq__(self, other):
            return isinstance(other, Broken) and self.v == other.v
        # __hash__ НЕ определён → Python ставит __hash__ = None.

    b = Broken(1)
    try:
        hash(b)
    except TypeError as exc:
        print(f"\n  Broken с __eq__ без __hash__ → {type(exc).__name__}: {exc}")
        print("  Решение: определить __hash__ или использовать @dataclass(frozen=True).")

    # ---------- Что будет, если НЕ определить __eq__ ----------
    class NoEq:
        pass

    a1 = NoEq()
    a2 = NoEq()
    print(f"\n  без __eq__: a1 == a2? {a1 == a2}  (по идентичности)")
    print(f"  a1 == a1? {a1 == a1}")


# =====================================================================
# 19. СРАВНЕНИЯ: __LT__, __LE__, __GT__, __GE__
# =====================================================================
def section_19_comparisons() -> None:
    """
    Операторы сравнения:
      <   → __lt__   (less than)
      <=  → __le__   (less or equal)
      >   → __gt__   (greater than)
      >=  → __ge__   (greater or equal)
      ==  → __eq__   (already covered)
      !=  → __ne__   (по умолчанию инвертирует __eq__)

    @total_ordering (functools) — по __eq__ и ОДНОМУ из __lt__/__le__/__gt__/__ge__
    генерирует остальные. Экономит код.
    """
    print("\n" + "=" * 60)
    print("19. СРАВНЕНИЯ")
    print("=" * 60)

    # ---------- Ручное определение всех методов ----------
    class Version:
        def __init__(self, major: int, minor: int) -> None:
            self.major = major
            self.minor = minor

        def __repr__(self) -> str:
            return f"Version({self.major}.{self.minor})"

        def __eq__(self, other: object) -> bool:
            if not isinstance(other, Version):
                return NotImplemented
            return (self.major, self.minor) == (other.major, other.minor)

        def __lt__(self, other: "Version") -> bool:
            return (self.major, self.minor) < (other.major, other.minor)

        def __le__(self, other: "Version") -> bool:
            return (self.major, self.minor) <= (other.major, other.minor)

        def __gt__(self, other: "Version") -> bool:
            return (self.major, self.minor) > (other.major, other.minor)

        def __ge__(self, other: "Version") -> bool:
            return (self.major, self.minor) >= (other.major, other.minor)

    v1 = Version(1, 2)
    v2 = Version(1, 10)
    print(f"  v1={v1!r}, v2={v2!r}")
    print(f"  v1 < v2?  {v1 < v2}")
    print(f"  v1 <= v2? {v1 <= v2}")
    print(f"  v1 > v2?  {v1 > v2}")
    print(f"  v1 >= v2? {v1 >= v2}")
    print(f"  v1 == v2? {v1 == v2}")
    print(f"  v1 != v2? {v1 != v2}  (автоматически — инверсия __eq__)")

    # ---------- @total_ordering ----------
    # Достаточно определить __eq__ и ОДИН метод сравнения (например, __lt__).
    # Остальные (__le__, __gt__, __ge__) будут сгенерированы.
    @total_ordering
    class Rank:
        def __init__(self, score: int) -> None:
            self.score = score

        def __repr__(self) -> str:
            return f"Rank({self.score})"

        def __eq__(self, other: object) -> bool:
            if not isinstance(other, Rank):
                return NotImplemented
            return self.score == other.score

        def __lt__(self, other: "Rank") -> bool:
            return self.score < other.score

    r1, r2 = Rank(10), Rank(20)
    print(f"\n  @total_ordering:")
    print(f"    r1={r1!r}, r2={r2!r}")
    print(f"    r1 < r2?  {r1 < r2}")
    print(f"    r1 <= r2? {r1 <= r2}  (сгенерировано)")
    print(f"    r1 > r2?  {r1 > r2}   (сгенерировано)")
    print(f"    r1 >= r2? {r1 >= r2}  (сгенерировано)")

    # ---------- Сортировка списка объектов ----------
    # sorted() использует __lt__ (или key=).
    versions = [Version(2, 0), Version(1, 10), Version(1, 2)]
    print(f"\n  sorted(versions) = {sorted(versions)}")


# =====================================================================
# 20. КОНТЕЙНЕРНЫЕ МЕТОДЫ: __LEN__, __GETITEM__ И ДР.
# =====================================================================
def section_20_container_methods() -> None:
    """
    Магические методы для работы как контейнер:
      __len__         — len(obj)
      __getitem__     — obj[key], итерация (fallback)
      __setitem__     — obj[key] = value
      __delitem__     — del obj[key]
      __contains__    — x in obj
      __reversed__    — reversed(obj)
    """
    print("\n" + "=" * 60)
    print("20. КОНТЕЙНЕРНЫЕ МЕТОДЫ")
    print("=" * 60)

    class Playlist:
        """Плейлист — контейнер треков с доступом по индексу и имени."""

        def __init__(self, name: str) -> None:
            self.name = name
            self._tracks: list[str] = []

        # len(playlist)
        def __len__(self) -> int:
            return len(self._tracks)

        # playlist[0], playlist["song"]
        def __getitem__(self, key):
            if isinstance(key, int):
                return self._tracks[key]
            if isinstance(key, str):
                for track in self._tracks:
                    if track == key:
                        return track
                raise KeyError(key)
            raise TypeError(f"неподдерживаемый ключ: {type(key).__name__}")

        # playlist[0] = "новая песня"
        def __setitem__(self, key: int, value: str) -> None:
            self._tracks[key] = value

        # del playlist[0]
        def __delitem__(self, key: int) -> None:
            del self._tracks[key]

        # "song" in playlist
        def __contains__(self, item: str) -> bool:
            return item in self._tracks

        # reversed(playlist)
        def __reversed__(self):
            return reversed(self._tracks)

        # Добавляем свой метод (не магический).
        def add(self, track: str) -> None:
            self._tracks.append(track)

        def __repr__(self) -> str:
            return f"Playlist({self.name!r}, {self._tracks!r})"

    pl = Playlist("Рок-хиты")
    pl.add("Bohemian Rhapsody")
    pl.add("Stairway to Heaven")
    pl.add("Back in Black")

    print(f"  len(pl) = {len(pl)}")
    print(f"  pl[0] = {pl[0]!r}")
    print(f"  pl[-1] = {pl[-1]!r}")
    print(f"  pl['Stairway to Heaven'] = {pl['Stairway to Heaven']!r}")

    pl[0] = "We Will Rock You"
    print(f"  после pl[0] = 'We Will Rock You': {pl._tracks}")

    print(f"  'Back in Black' in pl? {'Back in Black' in pl}")
    print(f"  'Nope' in pl?          {'Nope' in pl}")

    print(f"  reversed(pl) = {list(reversed(pl))}")

    del pl[1]
    print(f"  после del pl[1]: {pl._tracks}")

    # ---------- Итерация через __getitem__ (без __iter__) ----------
    # Если __iter__ не определён, но есть __getitem__, Python
    # всё равно позволит итерироваться по индексам 0, 1, 2...
    # до IndexError.
    print("\n  Итерация по pl через __getitem__:")
    for track in pl:
        print(f"    {track}")


# =====================================================================
# 21. __ITER__, __NEXT__ — ИТЕРАТОРЫ
# =====================================================================
def section_21_iterator() -> None:
    """
    ИТЕРАТОР — объект с методом __next__(), возвращающий
    следующий элемент или бросающий StopIteration.

    ИТЕРИРУЕМЫЙ (iterable) — объект с __iter__(), возвращающий итератор.

    Классическая реализация:
      class MyIter:
          def __iter__(self): return self
          def __next__(self): ... или raise StopIteration
    """
    print("\n" + "=" * 60)
    print("21. __ITER__, __NEXT__")
    print("=" * 60)

    # ---------- Класс-итератор ----------
    class Countdown:
        """Обратный отсчёт: n, n-1, ..., 1."""

        def __init__(self, start: int) -> None:
            self.current = start

        # __iter__ возвращает сам объект-итератор.
        def __iter__(self):
            return self

        # __next__ возвращает следующий элемент или StopIteration.
        def __next__(self):
            if self.current <= 0:
                raise StopIteration
            value = self.current
            self.current -= 1
            return value

    print("  Итерация по Countdown(3):")
    for x in Countdown(3):
        print(f"    {x}")

    # ---------- Итерируемый объект ----------
    # Класс с __iter__, возвращающим НОВЫЙ итератор каждый раз.
    # Так делают для контейнеров (list, dict и т.п.).
    class CountdownIterable:
        def __init__(self, start: int) -> None:
            self.start = start

        def __iter__(self):
            # Возвращаем свежий итератор — можно итерироваться многократно.
            return Countdown(self.start)

    ci = CountdownIterable(3)
    print(f"\n  повторная итерация по CountdownIterable(3):")
    print(f"    первый раз:  {list(ci)}")
    print(f"    второй раз:  {list(ci)}  (тот же результат)")

    # ---------- ВАЖНО: разница ----------
    # Countdown — итератор (одноразовый, после прохода исчерпан).
    # CountdownIterable — итерируемый (можно проходить многократно).

    c = Countdown(3)
    print(f"\n  Countdown (итератор) одноразовый:")
    print(f"    list(c) = {list(c)}")
    print(f"    list(c) = {list(c)}  (пусто — исчерпан)")


# =====================================================================
# 22. __CALL__ — ВЫЗЫВАЕМЫЕ ОБЪЕКТЫ
# =====================================================================
def section_22_call() -> None:
    """
    __call__ — делает экземпляр «вызываемым»: obj(args) работает
    как вызов функции.

    ЗАЧЕМ:
      - Функциональные объекты с состоянием.
      - Декораторы на классах.
      - Кеши, стратегии.
      - Замена замыканий.
    """
    print("\n" + "=" * 60)
    print("22. __CALL__ — ВЫЗЫВАЕМЫЕ ОБЪЕКТЫ")
    print("=" * 60)

    class Multiplier:
        """Объект-множитель: хранит коэффициент, умножает на него."""

        def __init__(self, factor: int) -> None:
            self.factor = factor

        def __call__(self, x: int) -> int:
            return x * self.factor

    double = Multiplier(2)
    triple = Multiplier(3)

    # Объект ведёт себя как функция.
    print(f"  double(5) = {double(5)}")
    print(f"  triple(5) = {triple(5)}")

    # callable() — проверка «можно ли вызвать».
    print(f"\n  callable(double) = {callable(double)}")
    print(f"  callable(42)     = {callable(42)}")

    # ---------- Класс с состоянием ----------
    # Классика: счётчик вызовов.
    class Counter:
        def __init__(self) -> None:
            self.count = 0

        def __call__(self, *args, **kwargs):
            self.count += 1
            return self.count

    counter = Counter()
    print(f"\n  счётчик вызовов:")
    print(f"    counter() = {counter()}")
    print(f"    counter() = {counter()}")
    print(f"    counter() = {counter()}")
    print(f"    counter.count = {counter.count}")

    # ---------- __call__ как декоратор ----------
    # Класс-декоратор:
    class Timer:
        def __init__(self, func):
            self.func = func

        def __call__(self, *args, **kwargs):
            import time
            t0 = time.perf_counter()
            result = self.func(*args, **kwargs)
            elapsed = time.perf_counter() - t0
            print(f"    [Timer] {self.func.__name__} заняла {elapsed:.6f} сек")
            return result

    @Timer
    def compute():
        return sum(range(100_000))

    print("\n  декоратор на классе:")
    compute()


# =====================================================================
# 23. АРИФМЕТИЧЕСКИЕ ОПЕРАТОРЫ
# =====================================================================
def section_23_arithmetic() -> None:
    """
    Магические методы для операторов:
      +   → __add__       -   → __sub__
      *   → __mul__       /   → __truediv__
      //  → __floordiv__  %   → __mod__
      **  → __pow__       @   → __matmul__
      &   → __and__       |   → __or__
      ^   → __xor__       <<  → __lshift__
      >>  → __rshift__    ~   → __invert__

    УНАРНЫЕ: __neg__ (-x), __pos__ (+x), __abs__ (abs(x)).

    Есть «отражённые» версии (__radd__, __rsub__, ...) — для случая
    op(not_my_type, my_obj), когда левый операнд не умеет.

    Есть «in-place» версии (__iadd__, __isub__, ...) — для +=, -=.
    """
    print("\n" + "=" * 60)
    print("23. АРИФМЕТИЧЕСКИЕ ОПЕРАТОРЫ")
    print("=" * 60)

    class Vector:
        """Двумерный вектор с поддержкой арифметики."""

        def __init__(self, x: float, y: float) -> None:
            self.x = x
            self.y = y

        def __repr__(self) -> str:
            return f"Vector({self.x}, {self.y})"

        # Сложение: v1 + v2 → __add__
        def __add__(self, other: "Vector") -> "Vector":
            if not isinstance(other, Vector):
                return NotImplemented
            return Vector(self.x + other.x, self.y + other.y)

        # Вычитание: v1 - v2 → __sub__
        def __sub__(self, other: "Vector") -> "Vector":
            if not isinstance(other, Vector):
                return NotImplemented
            return Vector(self.x - other.x, self.y - other.y)

        # Умножение на число: v * 2 → __mul__
        def __mul__(self, scalar: float) -> "Vector":
            if not isinstance(scalar, (int, float)):
                return NotImplemented
            return Vector(self.x * scalar, self.y * scalar)

        # Отражённое умножение: 2 * v → __rmul__
        # Без этого 2 * v не работало бы (int не умеет * Vector).
        def __rmul__(self, scalar: float) -> "Vector":
            return self.__mul__(scalar)

        # Унарный минус: -v → __neg__
        def __neg__(self) -> "Vector":
            return Vector(-self.x, -self.y)

        # abs(v) → __abs__ (модуль вектора)
        def __abs__(self) -> float:
            return (self.x ** 2 + self.y ** 2) ** 0.5

    v1 = Vector(1, 2)
    v2 = Vector(3, 4)

    print(f"  v1 = {v1!r}")
    print(f"  v2 = {v2!r}")
    print(f"  v1 + v2 = {v1 + v2!r}")
    print(f"  v1 - v2 = {v1 - v2!r}")
    print(f"  v1 * 2  = {v1 * 2!r}")
    print(f"  2 * v1  = {2 * v1!r}  (через __rmul__)")
    print(f"  -v1     = {-v1!r}")
    print(f"  abs(v2) = {abs(v2):.2f}")

    # ---------- In-place операторы ----------
    # += вызывает __iadd__, если определён, иначе __add__.
    # Для изменяемых объектов полезно, чтобы менять на месте.
    class MutableVector(Vector):
        def __iadd__(self, other: "MutableVector") -> "MutableVector":
            self.x += other.x
            self.y += other.y
            return self

    mv = MutableVector(1, 2)
    print(f"\n  до mv += Vector(10, 20): {mv!r}, id={id(mv)}")
    mv += MutableVector(10, 20)
    print(f"  после:                    {mv!r}, id={id(mv)}  (тот же объект!)")

    # ---------- NotImplemented в действии ----------
    # v1 + "hello" → Vector.__add__ вернул NotImplemented →
    # Python пробует str.__radd__ → NotImplemented →
    # TypeError.
    try:
        v1 + "hello"
    except TypeError as exc:
        print(f"\n  v1 + 'hello' → {type(exc).__name__}: {exc}")


# =====================================================================
# 24. КОНТЕКСТНЫЙ МЕНЕДЖЕР: __ENTER__, __EXIT__
# =====================================================================
def section_24_context_manager() -> None:
    """
    КОНТЕКСТНЫЙ МЕНЕДЖЕР — объект для использования в with.

    Протокол:
      __enter__(self)  — вызывается при входе в with;
                         возвращает значение для `as x`.
      __exit__(self, exc_type, exc_val, exc_tb) — вызывается при выходе.
                         Если вернуть True — исключение подавляется.

    КЛАССИЧЕСКИЕ ПРИМЕНЕНИЯ:
      - Управление ресурсами (файлы, соединения, блокировки).
      - Восстановление состояния (временная смена настроек).
      - Таймеры, замеры.
    """
    print("\n" + "=" * 60)
    print("24. КОНТЕКСТНЫЙ МЕНЕДЖЕР")
    print("=" * 60)

    class Timer:
        """Замеряет время выполнения блока with."""

        def __enter__(self):
            import time
            self.start = time.perf_counter()
            print("    [Timer] старт")
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            import time
            elapsed = time.perf_counter() - self.start
            print(f"    [Timer] прошло {elapsed:.6f} сек")
            if exc_type is not None:
                print(f"    [Timer] было исключение: {exc_type.__name__}: {exc_val}")
            # Возвращаем False — не подавляем исключение.
            return False

    print("  with Timer():")
    with Timer() as t:
        total = sum(range(100_000))
    print(f"  total = {total}")

    # ---------- Подавление исключения через __exit__ ----------
    class Suppress:
        """Подавляет ValueError внутри блока with."""

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            if exc_type is ValueError:
                print(f"    [Suppress] подавили: {exc_val}")
                return True   # подавляем!
            return False      # остальные — пробрасываем

    print("\n  with Suppress():")
    with Suppress():
        raise ValueError("это будет подавлено")
    print("  после with — код продолжается")

    # ---------- Возвращаемое значение __enter__ ----------
    class Resource:
        def __init__(self, name: str) -> None:
            self.name = name

        def __enter__(self):
            print(f"    [Resource] открываю {self.name}")
            return self          # ← это значение попадёт в `as x`

        def __exit__(self, *args):
            print(f"    [Resource] закрываю {self.name}")
            return False

    print("\n  with Resource('data.txt') as r:")
    with Resource("data.txt") as r:
        print(f"    работаю с {r.name}")


# =====================================================================
# 25. __BOOL__, __INT__, __FLOAT__, __INDEX__
# =====================================================================
def section_25_conversions() -> None:
    """
    Магические методы преобразования:
      __bool__   — bool(obj), if obj
      __int__    — int(obj)   (устаревает, лучше __index__)
      __float__  — float(obj)
      __str__    — str(obj)
      __index__  — для использования как индекса (bin/hex/range)
    """
    print("\n" + "=" * 60)
    print("25. ПРЕОБРАЗОВАНИЯ")
    print("=" * 60)

    class Money:
        def __init__(self, amount: float) -> None:
            self.amount = amount

        # bool(money) — True, если сумма не 0.
        def __bool__(self) -> bool:
            return self.amount != 0

        def __int__(self) -> int:
            return int(self.amount)

        def __float__(self) -> float:
            return float(self.amount)

        def __str__(self) -> str:
            return f"{self.amount:.2f}"

        def __repr__(self) -> str:
            return f"Money({self.amount!r})"

    m = Money(100.50)
    zero = Money(0)

    print(f"  str(m)   = {str(m)!r}")
    print(f"  int(m)   = {int(m)}")
    print(f"  float(m) = {float(m)}")
    print(f"  bool(m)  = {bool(m)}")
    print(f"  bool(zero) = {bool(zero)}")

    # ---------- Truthiness в if ----------
    if m:
        print(f"  m истинно (в if)")
    if not zero:
        print(f"  zero ложно (в if)")

    # ---------- __index__ ----------
    # Специальный метод для «целочисленного индекса».
    # Используется там, где нужен ИМЕННО int (bin, hex, oct, range,
    # срезы списков), чтобы избежать потери точности через float.
    class MyIndex:
        def __init__(self, value: int) -> None:
            self.value = value

        def __index__(self) -> int:
            return self.value

    idx = MyIndex(5)
    print(f"\n  __index__: bin(MyIndex(5)) = {bin(idx)}")
    print(f"  hex(MyIndex(15)) = {hex(MyIndex(15))}")


# =====================================================================
# 26. __DEL__ И СБОРКА МУСОРА
# =====================================================================
def section_26_del_gc() -> None:
    """
    __del__ — вызывается при удалении объекта (сборке мусора).
    ВАЖНО: момент вызова НЕ гарантирован! Не используйте для
    важной логики (сохранение данных, освобождение внешних
    ресурсов).

    ЛУЧШЕ: контекстные менеджеры (with) для освобождения ресурсов.

    СБОРКА МУСОРА:
      - CPython использует подсчёт ссылок + циклический GC.
      - Объект удаляется, когда на него нет ссылок.
      - Циклические ссылки очищает gc.collect() (обычно сам).
    """
    print("\n" + "=" * 60)
    print("26. __DEL__ И СБОРКА МУСОРА")
    print("=" * 60)

    class Resource:
        def __init__(self, name: str) -> None:
            self.name = name
            print(f"    [Resource.__init__] {name} создан")

        def __del__(self) -> None:
            # ВНИМАНИЕ: __del__ может вызываться в неожиданное время,
            # даже при завершении интерпретатора.
            print(f"    [Resource.__del__] {self.name} удаляется")

    # Создаём объект.
    print("  Создаём объект:")
    r = Resource("A")

    # Удаляем ссылку.
    print("\n  del r:")
    del r

    # ---------- Циклические ссылки ----------
    print("\n  Циклические ссылки:")
    class Node:
        def __init__(self, name: str) -> None:
            self.name = name
            self.other = None

        def __del__(self) -> None:
            print(f"    [Node.__del__] {self.name}")

    n1 = Node("A")
    n2 = Node("B")
    n1.other = n2
    n2.other = n1   # цикл!
    print("  n1 ↔ n2 (цикл создан)")

    # Удаляем внешние ссылки — цикл сам себя не освободит.
    del n1, n2
    print("  после del n1, n2 — объекты ещё не удалены (цикл)")

    # Принудительная сборка мусора.
    print("\n  gc.collect():")
    collected = gc.collect()
    print(f"  собрано объектов: {collected}")

    # ---------- Weak references ----------
    # weakref — ссылка, которая НЕ препятствует удалению объекта.
    # Полезно для кешей, наблюдателей.
    class Data:
        def __init__(self, value: int) -> None:
            self.value = value

    d = Data(42)
    ref = weakref.ref(d)
    print(f"\n  weakref: ref() = {ref()!r}")
    print(f"  ref().value = {ref().value}")
    del d
    print(f"  после del d: ref() = {ref()!r}  (объект удалён)")

    # ---------- ВАЖНО: избегайте __del__ ----------
    print("\n  Правило: НЕ полагайтесь на __del__.")
    print("  Используйте with / finally для освобождения ресурсов.")


# =====================================================================
# 27. __GETATTR__, __SETATTR__, __DELATTR__, __GETATTRIBUTE__
# =====================================================================
def section_27_attribute_hooks() -> None:
    """
    Хуки для работы с атрибутами:
      __getattr__(self, name)       — вызывается, если атрибут
                                       НЕ найден обычным способом.
                                       (исключение — AttributeError).
      __setattr__(self, name, val)  — вызывается при ЛЮБОМ присваивании.
      __delattr__(self, name)       — вызывается при del obj.name.
      __getattribute__(self, name)  — вызывается при ЛЮБОМ чтении
                                       (даже если атрибут есть).
                                       Осторожно: легко получить
                                       бесконечную рекурсию.

    ПОРЯДОК ПОИСКА ПРИ ЧТЕНИИ:
      1. __getattribute__ (всегда).
      2. Если обычный поиск не нашёл — __getattr__.
    """
    print("\n" + "=" * 60)
    print("27. ХУКИ АТРИБУТОВ")
    print("=" * 60)

    # ---------- __getattr__ — «значение по умолчанию» ----------
    # Классический приём: объект-заглушка, который возвращает
    # что-то осмысленное для отсутствующих атрибутов.
    class DynamicObject:
        def __init__(self, data: dict) -> None:
            self._data = data

        # Вызывается ТОЛЬКО если обычный поиск не нашёл.
        def __getattr__(self, name: str):
            print(f"    [__getattr__] ищем {name!r}")
            if name in self._data:
                return self._data[name]
            raise AttributeError(name)

    obj = DynamicObject({"foo": 1, "bar": 2})
    print(f"  obj.foo = {obj.foo}  (обычный поиск: нашёл в _data? нет -> __getattr__)")
    print(f"  obj.bar = {obj.bar}")

    try:
        obj.missing
    except AttributeError as exc:
        print(f"  obj.missing → AttributeError: {exc}")

    # ---------- __setattr__ — валидация при присваивании ----------
    # ВАЖНО: внутри __setattr__ НЕЛЬЗЯ делать `self.x = val` —
    # это вызовет __setattr__ снова (рекурсия!).
    # Обход: super().__setattr__(name, value) или object.__setattr__.
    class ValidatedPoint:
        def __init__(self, x: int, y: int) -> None:
            self.x = x    # вызовет __setattr__
            self.y = y

        def __setattr__(self, name: str, value) -> None:
            print(f"    [__setattr__] {name} = {value!r}")
            if name in ("x", "y") and value < 0:
                raise ValueError(f"{name} не может быть отрицательным")
            # super().__setattr__ — безопасный способ установить атрибут.
            super().__setattr__(name, value)

    print("\n  ValidatedPoint:")
    p = ValidatedPoint(3, 4)
    print(f"  p.x = {p.x}, p.y = {p.y}")

    try:
        p.x = -1
    except ValueError as exc:
        print(f"  p.x = -1 → {exc}")

    # ---------- __delattr__ ----------
    class ProtectedDelete:
        def __delattr__(self, name: str) -> None:
            print(f"    [__delattr__] {name}")
            if name == "important":
                raise AttributeError("нельзя удалять important")
            super().__delattr__(name)

    pd = ProtectedDelete()
    pd.important = "value"
    pd.other = "data"

    try:
        del pd.important
    except AttributeError as exc:
        print(f"\n  del pd.important → {exc}")

    del pd.other
    print("  del pd.other прошёл")

    # ---------- __getattribute__ — для ВСЕХ чтений ----------
    # Используйте ОСТОРОЖНО — легко получить рекурсию или
    # замедление. В 99% случаев хватает __getattr__.
    class LoggingAccess:
        def __init__(self) -> None:
            # Чтобы установить атрибут без бесконечной рекурсии:
            super().__setattr__("_log_enabled", True)

        def __getattribute__(self, name: str):
            # НЕ обращайтесь к self._log_enabled напрямую —
            # это снова вызовет __getattribute__!
            # Читаем через object.__getattribute__ или super().__getattribute__.
            log_enabled = super().__getattribute__("_log_enabled")
            if log_enabled and not name.startswith("_"):
                print(f"    [__getattribute__] читаем {name!r}")
            return super().__getattribute__(name)

    la = LoggingAccess()
    la.foo = 42
    print(f"\n  la.foo = {la.foo}  (через __getattribute__)")


# =====================================================================
# 28. __SLOTS__ — ЭКОНОМИЯ ПАМЯТИ
# =====================================================================
def section_28_slots() -> None:
    """
    __slots__ — список разрешённых атрибутов класса.

    ЗАЧЕМ:
      - Экономия памяти: вместо __dict__ у каждого экземпляра —
        фиксированные слоты. Для миллионов объектов — существенно.
      - Запрет на добавление «лишних» атрибутов.
      - Чуть быстрее доступ к атрибутам.

    ОГРАНИЧЕНИЯ:
      - Нельзя добавлять атрибуты, не указанные в __slots__.
      - Не работает множественное наследование с несколькими
        классами, у которых есть непустой __slots__ (конфликт).
      - Нет __dict__ → нельзя динамически добавлять атрибуты.
      - @property и другие дескрипторы работают через __slots__ не всегда.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Классы с миллионами экземпляров (графы, точки, ячейки).
      - Небольшие «записи» (Point, Rect).
    """
    print("\n" + "=" * 60)
    print("28. __SLOTS__")
    print("=" * 60)

    class PointNoSlots:
        """Обычный класс — есть __dict__."""
        def __init__(self, x: int, y: int) -> None:
            self.x = x
            self.y = y

    class PointWithSlots:
        """Класс со слотами — нет __dict__."""
        __slots__ = ("x", "y")

        def __init__(self, x: int, y: int) -> None:
            self.x = x
            self.y = y

    # Сравнение памяти.
    p1 = PointNoSlots(1, 2)
    p2 = PointWithSlots(1, 2)

    print(f"  Размер объекта:")
    print(f"    PointNoSlots:   {sys.getsizeof(p1)} байт (+ __dict__)")
    print(f"    PointWithSlots: {sys.getsizeof(p2)} байт")

    # Разница ещё больше, если у объекта есть __dict__.
    print(f"\n  p1.__dict__ = {p1.__dict__}")
    try:
        _ = p2.__dict__
    except AttributeError as exc:
        print(f"  p2.__dict__ → AttributeError  (нет __dict__)")

    # ---------- Запрет на новые атрибуты ----------
    p1.new_attr = "можно"     # обычный класс — можно.
    print(f"  p1.new_attr = {p1.new_attr!r}")

    try:
        p2.new_attr = "нельзя"
    except AttributeError as exc:
        print(f"  p2.new_attr → AttributeError: {exc}")

    # ---------- Наследование и __slots__ ----------
    # Подкласс может добавить свои слоты.
    class Point3D(PointWithSlots):
        __slots__ = ("z",)

        def __init__(self, x: int, y: int, z: int) -> None:
            super().__init__(x, y)
            self.z = z

    p3 = Point3D(1, 2, 3)
    print(f"\n  Point3D: x={p3.x}, y={p3.y}, z={p3.z}")

    # ---------- Практический совет ----------
    print("\n  Для обычного кода __slots__ НЕ НУЖЕН.")
    print("  Используйте только при подтверждённой проблеме с памятью.")
    print("  Часто альтернатива — dataclass(slots=True) (Python 3.10+).")


# =====================================================================
# 29. ДЕКОРАТОРЫ КЛАССОВ
# =====================================================================
def section_29_class_decorators() -> None:
    """
    ДЕКОРАТОР КЛАССА — функция, которая получает класс и возвращает
    (обычно тот же) класс, возможно, модифицированный.

    ЗАЧЕМ:
      - Автоматически добавлять методы/атрибуты.
      - Регистрировать класс в реестре.
      - Преобразовывать класс (как @dataclass).
      - Оборачивать методы.

    Синтаксис: @decorator перед class.
    """
    print("\n" + "=" * 60)
    print("29. ДЕКОРАТОРЫ КЛАССОВ")
    print("=" * 60)

    # ---------- Декоратор, добавляющий метод ----------
    def add_repr(cls):
        """Добавить метод __repr__ всем классам."""
        def __repr__(self) -> str:
            fields = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
            return f"{cls.__name__}({fields})"
        cls.__repr__ = __repr__
        return cls

    @add_repr
    class Person:
        def __init__(self, name: str, age: int) -> None:
            self.name = name
            self.age = age

    p = Person("Иван", 30)
    print(f"  Person с @add_repr: {p!r}")

    # ---------- Регистрация классов ----------
    REGISTRY: dict[str, type] = {}

    def register(cls):
        """Регистрирует класс в глобальном реестре."""
        REGISTRY[cls.__name__] = cls
        return cls

    @register
    class HandlerA:
        pass

    @register
    class HandlerB:
        pass

    print(f"\n  зарегистрировано: {list(REGISTRY.keys())}")

    # ---------- Декоратор с параметрами ----------
    # Если нужны параметры — декоратор превращается в фабрику
    # декораторов: def dec(arg): def wrapper(cls): ...
    def add_method(name: str, func):
        """Добавляет метод с заданным именем."""
        def decorator(cls):
            setattr(cls, name, func)
            return cls
        return decorator

    @add_method("hello", lambda self: f"Привет от {type(self).__name__}")
    class Greeter:
        pass

    g = Greeter()
    print(f"\n  Greeter.hello() = {g.hello()!r}")

    # ---------- Декоратор на __init_subclass__ ----------
    # Альтернатива декоратору: __init_subclass__ — автоматически
    # вызывается для каждого подкласса. Полезно для регистрации.
    class Plugin:
        plugins: dict[str, type] = {}

        def __init_subclass__(cls, **kwargs):
            super().__init_subclass__(**kwargs)
            Plugin.plugins[cls.__name__] = cls

    class PluginA(Plugin):
        pass

    class PluginB(Plugin):
        pass

    print(f"\n  через __init_subclass__: {list(Plugin.plugins.keys())}")


# =====================================================================
# 30. ДЕСКРИПТОРЫ
# =====================================================================
def section_30_descriptors() -> None:
    """
    ДЕСКРИПТОР — объект, определяющий поведение атрибута при
    чтении/установке/удалении.

    Протокол (хотя бы один метод):
      __get__(self, instance, owner)   — чтение.
      __set__(self, instance, value)   — присваивание.
      __delete__(self, instance)       — del.
      __set_name__(self, owner, name)  — вызывается при создании класса
                                          (получает имя атрибута).

    ФУНДАМЕНТ: @property, @classmethod, @staticmethod — всё это
    дескрипторы под капотом.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Повторяющаяся валидация/логика для многих атрибутов.
      - Кеширование на уровне атрибутов (@cached_property).
      - Атрибуты с типизацией.
      - Контроль доступа.
    """
    print("\n" + "=" * 60)
    print("30. ДЕСКРИПТОРЫ")
    print("=" * 60)

    # ---------- Классический пример: типизированный атрибут ----------
    class Typed:
        """Дескриптор: атрибут с проверкой типа."""

        def __init__(self, expected_type: type) -> None:
            self.expected_type = expected_type
            self.name = None   # имя атрибута, установится в __set_name__

        def __set_name__(self, owner, name: str) -> None:
            # Вызывается при создании класса-владельца.
            # owner — класс, name — имя атрибута.
            self.name = name

        def __get__(self, instance, owner=None):
            # При чтении через КЛАСС (instance=None) возвращаем сам дескриптор.
            if instance is None:
                return self
            # Хранилище значений — в словаре экземпляра.
            return instance.__dict__.get(self.name)

        def __set__(self, instance, value) -> None:
            if not isinstance(value, self.expected_type):
                raise TypeError(
                    f"{self.name}: ожидалось {self.expected_type.__name__}, "
                    f"получено {type(value).__name__}"
                )
            instance.__dict__[self.name] = value

    class Person:
        name = Typed(str)
        age = Typed(int)

        def __init__(self, name: str, age: int) -> None:
            self.name = name
            self.age = age

        def __repr__(self) -> str:
            return f"Person({self.name!r}, {self.age})"

    print("  Typed дескриптор:")
    p = Person("Иван", 30)
    print(f"    {p!r}")

    # Валидация работает автоматически.
    try:
        p.age = "тридцать"
    except TypeError as exc:
        print(f"    p.age = 'тридцать' → {exc}")

    try:
        p.name = 123
    except TypeError as exc:
        print(f"    p.name = 123 → {exc}")

    # ---------- Встроенные дескрипторы ----------
    # @property, @classmethod, @staticmethod — тоже дескрипторы.
    # Понимание этого полезно для написания своих.
    print("\n  Встроенные дескрипторы:")
    print("    property      — дескриптор с getter/setter/deleter")
    print("    classmethod   — дескриптор, передающий cls")
    print("    staticmethod  — дескриптор, не передающий ничего")


# =====================================================================
# 31. DATACLASSES КАК ООП-СРЕДСТВО
# =====================================================================
def section_31_dataclasses() -> None:
    """
    @dataclass — декоратор, автоматически генерирующий
    __init__, __repr__, __eq__ (и опционально другие методы)
    на основе аннотаций полей.

    Это ООП-инструмент — сокращает шаблонный код для
    «классов-данных».

    КОГДА ИСПОЛЬЗОВАТЬ:
      - DTO (объекты передачи данных).
      - Конфиги.
      - Результаты запросов.
      - Модели предметной области с минимумом логики.
    """
    print("\n" + "=" * 60)
    print("31. DATACLASSES")
    print("=" * 60)

    # ---------- Базовый dataclass ----------
    @dataclass
    class Point:
        x: int
        y: int
        z: int = 0    # значение по умолчанию

    p = Point(1, 2)
    print(f"  p = {p!r}")          # __repr__ сгенерирован
    print(f"  p == Point(1, 2)? {p == Point(1, 2)}")   # __eq__ сгенерирован

    # ---------- С методами ----------
    @dataclass
    class Rectangle:
        width: float
        height: float
        # init=False — не в __init__, вычислим в __post_init__.
        area: float = field(init=False)

        def __post_init__(self) -> None:
            """Вызывается после __init__."""
            if self.width <= 0 or self.height <= 0:
                raise ValueError("размеры > 0")
            self.area = self.width * self.height

        def describe(self) -> str:
            return f"{self.width}x{self.height} (S={self.area})"

    r = Rectangle(3, 4)
    print(f"\n  r = {r!r}")
    print(f"  r.describe() = {r.describe()!r}")

    # ---------- frozen=True — неизменяемый ----------
    @dataclass(frozen=True)
    class Config:
        host: str
        port: int = 8080

    cfg = Config("localhost")
    print(f"\n  frozen: {cfg!r}")
    try:
        cfg.port = 9090
    except Exception as exc:
        print(f"    cfg.port = 9090 → {type(exc).__name__}: {exc}")
    # frozen даёт __hash__ → можно использовать как ключ dict.
    print(f"    hash(cfg) = {hash(cfg)}")

    # ---------- order=True — сравнения ----------
    @dataclass(order=True)
    class Version:
        major: int
        minor: int

    print(f"\n  order: V(1,2) < V(1,10)? {Version(1, 2) < Version(1, 10)}")

    # ---------- Наследование dataclass'ов ----------
    @dataclass
    class Base:
        a: int
        b: int = 0

    @dataclass
    class Child(Base):
        c: int = 0

    ch = Child(1, 2, 3)
    print(f"\n  наследование: {ch!r}")

    # ---------- slots=True (Python 3.10+) ----------
    # Комбинирует dataclass с __slots__ для экономии памяти.
    @dataclass(slots=True)
    class PointSlots:
        x: int
        y: int

    ps = PointSlots(1, 2)
    print(f"\n  slots=True: {ps!r}")
    try:
        _ = ps.__dict__
    except AttributeError:
        print("    нет __dict__ — слоты работают")


# =====================================================================
# 32. MIXIN-КЛАССЫ
# =====================================================================
def section_32_mixins() -> None:
    """
    MIXIN — класс, который НЕ предназначен для самостоятельного
    использования, а «подмешивает» определённое поведение
    в другие классы через множественное наследование.

    ОСОБЕННОСТИ:
      - Обычно не имеет своего __init__.
      - Название заканчивается на «Mixin».
      - Небольшая, узкая функциональность.
      - Работает в паре с другими классами.

    ПРИМЕРЫ из stdlib:
      - collections.abc — абстрактные базовые классы.
      - socketserver.ThreadingMixIn.
    """
    print("\n" + "=" * 60)
    print("32. MIXIN-КЛАССЫ")
    print("=" * 60)

    # ---------- Mixin: логирование ----------
    class LoggingMixin:
        """Добавляет метод log() любому классу."""

        def log(self, msg: str) -> None:
            print(f"    [{type(self).__name__}] {msg}")

    # ---------- Mixin: сериализация в JSON ----------
    class JSONSerializableMixin:
        def to_json(self) -> str:
            import json
            return json.dumps(self.__dict__, ensure_ascii=False)

    # ---------- Основной класс ----------
    class User(LoggingMixin, JSONSerializableMixin):
        def __init__(self, name: str, age: int) -> None:
            self.name = name
            self.age = age

        def greet(self) -> None:
            self.log(f"привет, я {self.name}")
            print(f"    Я {self.name}, {self.age} лет")

    u = User("Иван", 30)
    u.greet()
    print(f"  u.to_json() = {u.to_json()!r}")

    # ---------- Порядок MRO ----------
    print(f"\n  User.__mro__ = {[cls.__name__ for cls in User.__mro__]}")

    # ---------- Правила хорошего тона ----------
    print("\n  Правила для mixin'ов:")
    print("    - заканчивайте имя на Mixin;")
    print("    - обычно без __init__;")
    print("    - используйте super() корректно;")
    print("    - не полагайтесь на конкретный тип self.")


# =====================================================================
# 33. МЕТАКЛАССЫ (ВВЕДЕНИЕ)
# =====================================================================
def section_33_metaclasses() -> None:
    """
    МЕТАКЛАСС — «класс классов». Класс, экземплярами которого
    являются классы.

    Все классы в Python — экземпляры type:
      type(int) is type → True.

    Свой метакласс — контроль над СОЗДАНИЕМ класса:
      - Изменять/добавлять атрибуты и методы.
      - Валидировать определение класса.
      - Регистрировать классы.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Фреймворки (Django Models, SQLAlchemy).
      - ORM, системы плагинов.
      - Регистрация по декларативному описанию.

    В 99% случаев хватает @dataclass, __init_subclass__,
    декораторов класса. Метаклассы — для особых случаев.
    """
    print("\n" + "=" * 60)
    print("33. МЕТАКЛАССЫ (ВВЕДЕНИЕ)")
    print("=" * 60)

    # ---------- Проверка: всё — type ----------
    print(f"  type(42) = {type(42).__name__}")
    print(f"  type(int) = {type(int).__name__}  (int — экземпляр type)")
    print(f"  type(type) = {type(type).__name__}")

    # ---------- Минимальный метакласс ----------
    class MyMeta(type):
        """Метакласс, который добавляет метод 'say' любому классу."""

        def __new__(mcs, name, bases, namespace, **kwargs):
            # name — имя класса.
            # bases — кортеж базовых классов.
            # namespace — словарь атрибутов класса.
            cls = super().__new__(mcs, name, bases, namespace, **kwargs)
            # Добавляем метод say().
            cls.say = lambda self: f"Привет от {self.__class__.__name__}"
            return cls

        def __init__(cls, name, bases, namespace, **kwargs):
            # __init__ вызывается после __new__ (необязательно).
            super().__init__(name, bases, namespace, **kwargs)

    # Класс, созданный с указанным метаклассом.
    class MyClass(metaclass=MyMeta):
        def hello(self) -> str:
            return "hello"

    obj = MyClass()
    print(f"\n  MyClass создан метаклассом:")
    print(f"    obj.hello() = {obj.hello()!r}")
    print(f"    obj.say() = {obj.say()!r}  (добавлен метаклассом)")

    # ---------- Регистрация классов через метакласс ----------
    class RegistryMeta(type):
        registry: dict[str, type] = {}

        def __new__(mcs, name, bases, namespace, **kwargs):
            cls = super().__new__(mcs, name, bases, namespace, **kwargs)
            # Пропускаем сам базовый класс.
            if name != "Base":
                mcs.registry[name] = cls
            return cls

    class Base(metaclass=RegistryMeta):
        pass

    class ServiceA(Base):
        pass

    class ServiceB(Base):
        pass

    print(f"\n  реестр через метакласс: {list(RegistryMeta.registry.keys())}")

    # ---------- Простой пример: проверка __init__ ----------
    # Метакласс может требовать, чтобы у каждого класса был __init__.
    class RequireInitMeta(type):
        def __new__(mcs, name, bases, namespace, **kwargs):
            if name != "Base" and "__init__" not in namespace:
                # Не ругаемся, если унаследован — упрощённо.
                pass
            return super().__new__(mcs, name, bases, namespace, **kwargs)

    print("\n  Метаклассы — мощный, но редкий инструмент.")
    print("  Сначала попробуйте @dataclass, __init_subclass__, декораторы.")


# =====================================================================
# 34. PROTOCOL — УТИНАЯ ТИПИЗАЦИЯ ФОРМАЛЬНО
# =====================================================================
def section_34_protocol() -> None:
    """
    Protocol (typing) — формальный способ описать «утиную типизацию»
    для проверки типов (mypy).

    ЗАЧЕМ:
      - Статическая проверка типов без наследования.
      - Явный контракт: «объект должен иметь такие методы».
      - Struct-подход (как в Go).

    В РАНТАЙМЕ:
      - Protocol — обычный класс.
      - @runtime_checkable позволяет isinstance(obj, MyProtocol)
        (проверяет НАЛИЧИЕ методов, не сигнатуры).

    ЗАЧЕМ ЭТО НУЖНО:
      - «Номинальное» наследование (ABC) связывает классы.
      - Protocol — «структурное»: не важно, кто ты, важно,
        что у тебя есть нужные методы.
    """
    print("\n" + "=" * 60)
    print("34. PROTOCOL")
    print("=" * 60)

    # ---------- Определение протокола ----------
    # @runtime_checkable — позволяет isinstance().
    @runtime_checkable
    class Drawable(Protocol):
        """Всё, что умеет рисоваться."""

        def draw(self) -> str:
            ...

    class Circle:
        def draw(self) -> str:
            return "рисуем круг"

    class Square:
        def draw(self) -> str:
            return "рисуем квадрат"

    class NotDrawable:
        def foo(self) -> str:
            return "не умею рисовать"

    # ---------- Использование ----------
    c = Circle()
    s = Square()
    nd = NotDrawable()

    print(f"  isinstance(Circle(), Drawable)    = {isinstance(c, Drawable)}")
    print(f"  isinstance(Square(), Drawable)    = {isinstance(s, Drawable)}")
    print(f"  isinstance(NotDrawable(), Drawable)= {isinstance(nd, Drawable)}")

    # ---------- Функция, принимающая «любой drawable» ----------
    def render_all(items: list[Drawable]) -> None:
        for item in items:
            print(f"    {item.draw()}")

    print("\n  render_all([Circle(), Square()]):")
    render_all([c, s])

    # ---------- ВАЖНО ----------
    # В рантайме isinstance проверяет только НАЛИЧИЕ атрибутов,
    # не сигнатуры. mypy проверяет сигнатуры статически.
    print("\n  В рантайме: isinstance проверяет наличие методов.")
    print("  Статически (mypy): проверяются сигнатуры.")


# =====================================================================
# 35. ИТОГОВАЯ ШПАРГАЛКА
# =====================================================================
def section_35_cheatsheet() -> None:
    """
    Краткая сводка по магическим методам и ключевым приёмам ООП.
    """
    print("\n" + "=" * 60)
    print("35. ШПАРГАЛКА")
    print("=" * 60)

    print("""
  МАГИЧЕСКИЕ МЕТОДЫ (часто используемые):

  Создание/уничтожение:
    __new__(cls, ...)        — создание объекта
    __init__(self, ...)      — инициализация
    __del__(self)            — уничтожение (не полагайтесь!)

  Представление:
    __str__(self)            — str(obj), print(obj)
    __repr__(self)           — repr(obj), для отладки
    __format__(self, spec)   — f"{obj:spec}"

  Сравнения:
    __eq__ / __ne__          — == и !=
    __lt__ / __le__ / __gt__ / __ge__ — <, <=, >, >=
    __hash__(self)           — hash(obj)
    (используйте @total_ordering)

  Контейнер:
    __len__(self)            — len(obj)
    __getitem__(self, key)   — obj[key]
    __setitem__(self, k, v)  — obj[k] = v
    __delitem__(self, key)   — del obj[key]
    __contains__(self, x)    — x in obj

  Итерация:
    __iter__(self)           — iter(obj) → итератор
    __next__(self)           — next(iterator)
    __reversed__(self)       — reversed(obj)

  Арифметика:
    __add__, __sub__, __mul__, __truediv__, __floordiv__, __mod__,
    __pow__, __and__, __or__, __xor__, __lshift__, __rshift__
    + отражённые: __radd__, __rsub__, ...
    + in-place: __iadd__, __isub__, ...
    + унарные: __neg__, __pos__, __abs__

  Преобразования:
    __bool__   — bool(obj)
    __int__    — int(obj)
    __float__  — float(obj)
    __index__  — для индексов (bin, hex, срезы)

  Контекстный менеджер:
    __enter__(self)          — with obj as x: (x = __enter__())
    __exit__(self, *exc)     — при выходе из with

  Атрибуты:
    __getattr__(self, name)      — если НЕ найден
    __getattribute__(self, name) — при ЛЮБОМ чтении
    __setattr__(self, name, val) — при присваивании
    __delattr__(self, name)      — при удалении

  Вызов:
    __call__(self, *args)    — obj(args)

  Дескрипторы:
    __get__, __set__, __delete__, __set_name__

  Ключевые ООП-инструменты:
    @classmethod     — метод класса (cls)
    @staticmethod    — статический метод
    @property        — свойство (getter/setter/deleter)
    @dataclass       — автогенерация __init__/__repr__/__eq__
    @total_ordering  — по __eq__ + одному генерирует остальные
    @cached_property — кешируемое свойство
    ABC, @abstractmethod — абстрактные классы
    __slots__        — экономия памяти
    __init_subclass__ — хук на создание подкласса
    super()          — вызов родителя по MRO
    """)


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================
def main() -> None:
    """Прогоняет все разделы подряд."""
    print("=" * 60)
    print("ООП В PYTHON — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    section_01_basic()
    section_02_constructors()
    section_03_attributes()
    section_04_instance_methods()
    section_05_classmethod()
    section_06_staticmethod()
    section_07_property()
    section_08_encapsulation()
    section_09_name_mangling()
    section_10_single_inheritance()
    section_11_super()
    section_12_override()
    section_13_multiple_inheritance()
    section_14_polymorphism()
    section_15_abc()
    section_16_composition()
    section_17_str_repr()
    section_18_eq_hash()
    section_19_comparisons()
    section_20_container_methods()
    section_21_iterator()
    section_22_call()
    section_23_arithmetic()
    section_24_context_manager()
    section_25_conversions()
    section_26_del_gc()
    section_27_attribute_hooks()
    section_28_slots()
    section_29_class_decorators()
    section_30_descriptors()
    section_31_dataclasses()
    section_32_mixins()
    section_33_metaclasses()
    section_34_protocol()
    section_35_cheatsheet()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
