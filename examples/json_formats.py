# -*- coding: utf-8 -*-
"""
====================================================================
ПОЛНОЕ РУКОВОДСТВО ПО МОДУЛЮ JSON В PYTHON (С КОММЕНТАРИЯМИ)
====================================================================

Цель файла — показать ВСЕ основные приёмы работы с встроенным
модулем json в одном рабочем примере.

Что демонстрируется:
- Сериализация Python -> JSON: json.dumps(), json.dump()
- Десериализация JSON -> Python: json.loads(), json.load()
- Все ключевые параметры: indent, ensure_ascii, sort_keys,
  separators, default, object_hook, parse_float, parse_int,
  skipkeys, allow_nan
- Обработка ошибок: json.JSONDecodeError
- Соответствие типов Python ↔ JSON
- Работа с Unicode и кириллицей
- Вложенные структуры (dict внутри list внутри dict)
- Сериализация собственных классов через default
- Реконструкция объектов через object_hook
- JSON Lines (NDJSON): одна строка = один JSON-объект
- Чтение и запись файлов с правильной кодировкой

Запуск:
    python json_formats.py
====================================================================
"""

import json
import tempfile
# json — стандартная библиотека Python (входит в поставку).
# API минималистичный:
#   dumps/loads — работа со СТРОКАМИ
#   dump/load   — работа с ФАЙЛАМИ (или любым file-like объектом)
# Мнемоника: «s» на конце = string.

from pathlib import Path
# pathlib — удобная работа с путями к файлам.


# =====================================================================
# СООТВЕТСТВИЕ ТИПОВ PYTHON ↔ JSON
# =====================================================================
# Python          ->   JSON            ->   Python (обратно)
# -------------------------------------------------------------
# dict            ->   object          ->   dict
# list, tuple     ->   array           ->   list (tuple станет list!)
# str             ->   string          ->   str
# int             ->   number          ->   int
# float           ->   number          ->   float
# True / False    ->   true / false    ->   True / False
# None            ->   null            ->   None
#
# ВАЖНО про потери при сериализации:
# - tuple превращается в list и обратно УЖЕ НЕ станет tuple.
# - Ключи dict должны быть строками; int-ключи при dumps станут
#   строками ("1" вместо 1).
# - Множества (set), даты (datetime), байты (bytes), объекты
#   пользовательских классов НЕ сериализуются без default!
#   (см. ниже «СЕРИАЛИЗАЦИЯ СВОИХ КЛАССОВ»)


# =====================================================================
# 1. БАЗОВАЯ СЕРИАЛИЗАЦИЯ: Python -> JSON-строка
# =====================================================================
def demo_dumps() -> None:
    """
    json.dumps(obj) — превращает Python-объект в JSON-строку.

    Принимает:
      obj               — любой сериализуемый объект
      indent            — отступы (для красивой печати)
      ensure_ascii      — экранировать ли не-ASCII как \\uXXXX
      sort_keys         — сортировать ли ключи dict
      separators        — разделители между элементами
      default           — функция для «несериализуемых» объектов
      ensure_ascii=False — оставлять кириллицу как есть
    """
    print("\n--- 1. Базовая сериализация (dumps) ---")

    # Простой словарь — сердце JSON.
    data = {
        "name": "Иван",
        "age": 30,
        "active": True,
        "score": 95.5,
        "tags": ["python", "sql"],
        "address": {
            "city": "Москва",
            "zip": "101000",
        },
        "note": None,   # None -> null в JSON
    }

    # ---------- Минимальный вариант ----------
    # Возвращает строку БЕЗ пробелов и переносов:
    # '{"name": "Иван", "age": 30, ...}'
    # По умолчанию ensure_ascii=True — вся кириллица станет
    # последовательностью \uXXXX:
    #   {"name": "\u0418\u0432\u0430\u043d", ...}
    # Это некрасиво, но безопасно для ASCII-каналов (email и т.п.).
    s_min = json.dumps(data)
    print("  dumps по умолчанию (кириллица экранирована):")
    print("   ", s_min[:80], "...")

    # ---------- ensure_ascii=False ----------
    # Оставляем кириллицу как есть. Это правильный выбор для
    # файлов и HTTP-ответов, где кодировка задана как UTF-8.
    s_utf8 = json.dumps(data, ensure_ascii=False)
    print("\n  ensure_ascii=False (кириллица как есть):")
    print("   ", s_utf8)

    # ---------- indent для «красивой» печати ----------
    # indent=2 — вложить на 2 пробела на каждый уровень.
    # Добавляет переводы строк между элементами.
    # Часто используется для отладки и «читаемых» файлов.
    s_pretty = json.dumps(data, ensure_ascii=False, indent=2)
    print("\n  indent=2 (многострочный, с отступами):")
    print(s_pretty)

    # ---------- sort_keys ----------
    # Ключи dict в Python сохраняют порядок вставки, но JSON-спека
    # его не гарантирует. sort_keys=True сортирует их по алфавиту.
    # Полезно для стабильного вывода (например, при сравнении
    # файлов через git diff).
    print("\n  sort_keys=True (ключи по алфавиту):")
    print(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2))

    # ---------- separators ----------
    # По умолчанию (indent=None): separators=(", ", ": ").
    # С indent — меняется на (",", ": ").
    # Для «компактного» JSON (например, в теле HTTP-запроса)
    # можно убрать пробелы: separators=(",", ":").
    # Для «плотного» варианта:
    compact = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    print("\n  separators=(',', ':') — компактный:")
    print("   ", compact)

    # ---------- skipkeys ----------
    # Если в dict есть ключ НЕ строкового типа (например, int),
    # JSON его сериализует, приведя к строке: 1 -> "1".
    # Но если ключ вообще не сериализуем (например, кортеж),
    # возникнет TypeError. skipkeys=True молча пропускает такие.
    weird = {"ok": 1, (1, 2): "bad"}   # ключ-кортеж — ошибка
    try:
        json.dumps(weird)
    except TypeError as exc:
        print(f"\n  TypeError без skipkeys: {exc}")
    print("  skipkeys=True пропускает проблемный ключ:")
    print("   ", json.dumps(weird, skipkeys=True))

    # ---------- allow_nan ----------
    # float('nan') и float('inf') НЕ входят в стандарт JSON.
    # По умолчанию Python сериализует их в нестандартные
    # литералы NaN, Infinity, -Infinity (не все парсеры их примут).
    # allow_nan=False запрещает и бросает ValueError — строгий режим.
    print("\n  allow_nan=False — строгий режим (NaN/Inf запрещены):")
    try:
        json.dumps({"x": float("nan")}, allow_nan=False)
    except ValueError as exc:
        print(f"   ValueError: {exc}")
    print("  allow_nan=True (по умолчанию) — NaN превратится в 'NaN':")
    print("   ", json.dumps({"x": float("nan")}))


# =====================================================================
# 2. БАЗОВАЯ ДЕСЕРИАЛИЗАЦИЯ: JSON-строка -> Python
# =====================================================================
def demo_loads() -> None:
    """
    json.loads(s) — превращает JSON-строку в Python-объект.

    Принимает:
      s             — строка с JSON
      object_hook   — функция для пост-обработки каждого dict
      parse_float   — своя функция для чисел с точкой
      parse_int     — своя функция для целых
    """
    print("\n--- 2. Десериализация (loads) ---")

    s = '''
    {
        "name": "Мария",
        "age": 25,
        "active": true,
        "score": 88.5,
        "tags": ["python", "tkinter"],
        "address": {"city": "СПб", "zip": "190000"},
        "note": null
    }
    '''

    # loads — «load string». Принимает str, bytes или bytearray.
    data = json.loads(s)
    print("  Результат:", type(data).__name__)
    print(f"  name  = {data['name']!r}")
    print(f"  age   = {data['age']!r} (тип: {type(data['age']).__name__})")
    print(f"  score = {data['score']!r} (тип: {type(data['score']).__name__})")
    print(f"  active= {data['active']!r} (тип: {type(data['active']).__name__})")
    print(f"  note  = {data['note']!r}")

    # ---------- parse_float / parse_int ----------
    # По умолчанию float'ы парсятся во float, int'ы в int.
    # parse_float/parse_int позволяют перехватить процесс.
    # Классический приём — использовать Decimal для денег,
    # чтобы избежать погрешностей float (0.1 + 0.2 != 0.3).
    from decimal import Decimal
    data_dec = json.loads(
        s,
        parse_float=Decimal,   # все дробные -> Decimal
    )
    print(f"\n  parse_float=Decimal -> score: {data_dec['score']!r} "
          f"(тип: {type(data_dec['score']).__name__})")

    # parse_int пригодится, например, для приведения int -> float
    # или для BigInt-эмуляции (в Python ints и так произвольной длины).


# =====================================================================
# 3. РАБОТА С ФАЙЛАМИ: dump() и load()
# =====================================================================
def demo_files(tmp_path: Path = None) -> None:
    """
    json.dump(obj, fp) — записывает JSON в файл (file-like объект).
    json.load(fp)      — читает JSON из файла.
    """
    if tmp_path is None:  # запуск без pytest: своя временная папка
        tmp_path = Path(tempfile.mkdtemp(prefix="json_demo_"))

    print("\n--- 3. Работа с файлами (dump / load) ---")

    data = {
        "users": [
            {"id": 1, "name": "Иван", "roles": ["admin", "user"]},
            {"id": 2, "name": "Мария", "roles": ["user"]},
        ],
        "total": 2,
    }

    json_file = tmp_path / "users.json"

    # ---------- ЗАПИСЬ: json.dump ----------
    # Открываем файл в текстовом режиме ("w") с явной кодировкой.
    # encoding="utf-8" ОБЯЗАТЕЛЕН для кириллицы на Windows —
    # иначе по умолчанию может взяться cp1251 и возникнут кракозябры.
    # newline="\n" — фиксируем перевод строки (кроссплатформенно).
    with open(json_file, "w", encoding="utf-8", newline="\n") as f:
        # indent=2 + ensure_ascii=False — читаемый файл с кириллицей.
        # Это правильные настройки для «человеческих» конфигов.
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"  Записано в: {json_file}")

    # ---------- ЧТЕНИЕ: json.load ----------
    with open(json_file, "r", encoding="utf-8") as f:
        loaded = json.load(f)

    # Сравнение: данные идентичны исходным.
    print(f"  Прочитано: users={len(loaded['users'])}, total={loaded['total']}")
    print(f"  Первый пользователь: {loaded['users'][0]}")


# =====================================================================
# 4. ОБРАБОТКА ОШИБОК: JSONDecodeError
# =====================================================================
def demo_errors() -> None:
    """
    При парсинге некорректного JSON возникает json.JSONDecodeError.
    """
    print("\n--- 4. Обработка ошибок ---")

    bad = '{"name": "Иван", "age": 30,}'   # лишняя запятая в конце

    try:
        json.loads(bad)
    except json.JSONDecodeError as exc:
        # Полезные поля исключения:
        #   exc.msg   — текст ошибки
        #   exc.lineno — номер строки (с 1)
        #   exc.colno — номер колонки (с 1)
        #   exc.pos   — позиция в строке (с 0)
        #   exc.doc   — исходный документ
        print(f"  Ошибка: {exc.msg}")
        print(f"  Строка {exc.lineno}, колонка {exc.colno}, позиция {exc.pos}")
        # Первые 40 символов — чтобы показать место проблемы.
        print(f"  Фрагмент: {exc.doc[:40]!r}")

    # Другой частый случай — пустая строка.
    try:
        json.loads("")
    except json.JSONDecodeError as exc:
        print(f"  Пустая строка -> {exc.msg}")

    # Неверный тип аргумента (не строка/не bytes).
    try:
        json.loads(123)   # int не является JSON-строкой
    except TypeError as exc:
        print(f"  Неверный тип -> TypeError: {exc}")


# =====================================================================
# 5. СЕРИАЛИЗАЦИЯ СВОИХ КЛАССОВ: параметр default
# =====================================================================
# Модуль json «из коробки» НЕ умеет сериализовать:
#   - объекты пользовательских классов
#   - datetime/date/time
#   - Decimal
#   - set
#   - bytes
# Для этого есть параметр default=функция(obj) -> сериализуемое значение.
# Функция вызывается ТОЛЬКО для тех объектов, которые json не понял.

class User:
    """Пример собственного класса, который мы хотим сериализовать."""

    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

    def to_dict(self) -> dict:
        """Ручной способ: явно возвращаем словарь."""
        return {"__type__": "User", "name": self.name, "age": self.age}

    def __repr__(self) -> str:
        return f"User(name={self.name!r}, age={self.age!r})"


def default_serializer(obj):
    """
    Функция-помощник для json.dumps(default=...).

    Вызывается, когда json встречает объект, который НЕ умеет
    сериализовать. Должна вернуть что-то сериализуемое (dict,
    list, str, число, bool, None) ИЛИ бросить TypeError.
    """
    # Рекомендуемый шаблон: проверяем известные типы по очереди.
    if isinstance(obj, User):
        # Вариант 1: помечаем «тип» служебным ключом __type__,
        # чтобы потом можно было реконструировать (см. object_hook).
        return obj.to_dict()

    if isinstance(obj, set):
        # set в JSON не существует — превращаем в список.
        # ВНИМАНИЕ: обратное превращение (list -> set) уже не
        # автоматическое, придётся делать вручную.
        return sorted(obj)

    if isinstance(obj, bytes):
        # bytes в JSON не существует. Обычно кодируют в base64.
        # Здесь для простоты — строка.
        return obj.decode("utf-8", errors="replace")

    # Для всего неизвестного — стандартная ошибка.
    # Если её не бросить, JSON молча продолжит и «съест» данные.
    raise TypeError(f"Объект типа {type(obj).__name__} не сериализуется")


def demo_default() -> None:
    """Демонстрирует serialization через default=."""
    print("\n--- 5. Сериализация своих классов (default=) ---")

    user = User("Иван", 30)
    data = {
        "owner": user,
        "tags": {"admin", "active"},     # set
        "note": b"hello",                # bytes
    }

    s = json.dumps(data, ensure_ascii=False, default=default_serializer, indent=2)
    print(s)


# =====================================================================
# 6. РЕКОНСТРУКЦИЯ ОБЪЕКТОВ: параметр object_hook
# =====================================================================
# object_hook — обратная операция к default. Функция вызывается
# для КАЖДОГО dict, который возникает при парсинге. Может вернуть
# что угодно — обычно либо сам dict, либо объект-замену.
# Классический приём: смотрим на служебный ключ __type__ и
# превращаем dict обратно в экземпляр класса.

def object_hook(d: dict):
    """
    Восстанавливает объекты User из помеченных dict.

    Вызывается для КАЖДОГО dict'а в JSON-документе. Так что
    ВСЕГДА возвращаем что-то (как минимум d) — иначе данные
    потеряются.
    """
    if d.get("__type__") == "User":
        return User(d["name"], d["age"])
    # Не наш объект — возвращаем как есть.
    return d


def demo_object_hook() -> None:
    """Показывает, как вернуть класс из JSON."""
    print("\n--- 6. Реконструкция объектов (object_hook) ---")

    s = '{"owner": {"__type__": "User", "name": "Иван", "age": 30}}'
    data = json.loads(s, object_hook=object_hook)

    print(f"  owner: {data['owner']!r}")
    print(f"  Тип owner: {type(data['owner']).__name__}")   # User
    # Проверяем, что это действительно объект, а не dict:
    assert isinstance(data["owner"], User)
    assert data["owner"].name == "Иван"


# =====================================================================
# 7. ВЛОЖЕННЫЕ СТРУКТУРЫ И ГЛУБОКАЯ КОПИЯ
# =====================================================================
def demo_nested() -> None:
    """
    JSON идеально подходит для вложенных структур.
    Классический приём — «глубокая копия» через dumps+loads.
    """
    print("\n--- 7. Вложенные структуры ---")

    original = {
        "users": [
            {"id": 1, "name": "Иван", "tags": ["python", "sql"]},
            {"id": 2, "name": "Мария", "tags": ["tkinter"]},
        ],
        "meta": {"version": 1, "author": "admin"},
    }

    # dumps -> loads = глубокая копия через сериализацию.
    # В отличие от copy.copy() (поверхностная копия) и copy.deepcopy(),
    # этот способ работает только для JSON-сериализуемых данных,
    # зато даёт «свежие» объекты, никак не связанные с оригиналом.
    clone = json.loads(json.dumps(original))

    # Меняем клон — оригинал не затронут.
    clone["users"][0]["name"] = "ИЗМЕНЕНО"
    print(f"  Оригинал: {original['users'][0]['name']}")
    print(f"  Клон:     {clone['users'][0]['name']}")


# =====================================================================
# 8. JSON LINES (NDJSON)
# =====================================================================
def demo_json_lines(tmp_path: Path = None) -> None:
    """
    JSON Lines (aka NDJSON): одна строка = один независимый
    JSON-объект. Формат популярен для логов, потоковых данных,
    больших датасетов (удобно читать построчно, не парся
    весь файл целиком).

    Правила:
    - Каждая строка — валидный JSON.
    - Никаких переносов внутри объекта.
    - Разделитель — "\\n".
    """
    if tmp_path is None:  # запуск без pytest: своя временная папка
        tmp_path = Path(tempfile.mkdtemp(prefix="json_demo_"))

    print("\n--- 8. JSON Lines (NDJSON) ---")

    events = [
        {"event": "login", "user": "ivan", "ts": 1700000001},
        {"event": "click", "user": "ivan", "button": "ok"},
        {"event": "logout", "user": "ivan"},
    ]

    ndjson_file = tmp_path / "events.ndjson"

    # ---------- ЗАПИСЬ: одна строка = один json.dumps ----------
    with open(ndjson_file, "w", encoding="utf-8") as f:
        for ev in events:
            # separators — компактно, без лишних пробелов.
            f.write(json.dumps(ev, ensure_ascii=False,
                               separators=(",", ":")) + "\n")

    print(f"  Записано {len(events)} событий в {ndjson_file}")

    # ---------- ЧТЕНИЕ: построчный цикл с json.loads ----------
    with open(ndjson_file, "r", encoding="utf-8") as f:
        # Итерируемся по строкам — память тратится только на одну.
        for i, line in enumerate(f, start=1):
            # Пропускаем пустые строки (могут быть в конце файла).
            if not line.strip():
                continue
            event = json.loads(line)
            print(f"  [{i}] {event}")


# =====================================================================
# 9. ПОЛЕЗНЫЕ ПРИЁМЫ
# =====================================================================
def demo_tips() -> None:
    """
    Небольшие полезности, которые часто нужны на практике.
    """
    print("\n--- 9. Полезные приёмы ---")

    # --- 9.1. pretty-print прямо в консоль ---
    data = {"a": 1, "b": {"c": [1, 2, 3]}}
    print("\n  json.dumps(indent=2) для отладки:")
    print(json.dumps(data, indent=2))

    # --- 9.2. Проверка «это валидный JSON?» без исключений ---
    # Иногда нужно не «поймать», а «проверить». Приём:
    def is_valid_json(s: str) -> bool:
        try:
            json.loads(s)
            return True
        except (json.JSONDecodeError, TypeError):
            return False

    print(f"\n  '{{}}' валидный?      {is_valid_json('{}')}")
    print(f"  '{{bad}}' валидный?   {is_valid_json('{bad}')}")

    # --- 9.3. Числовые ключи в dict ---
    # JSON требует, чтобы ключи были строками.
    # При dumps int-ключи превратятся в строки:
    #   {1: "a"} -> '{"1": "a"}'
    # При loads обратно получится {"1": "a"} (строкой!).
    d = {1: "one", 2: "two"}
    s = json.dumps(d)
    print(f"\n  int-ключи при dumps: {s}")
    back = json.loads(s)
    print(f"  после loads: {back} (ключи — строки!)")

    # --- 9.4. Компактная передача «сложного» через Base64 ---
    # bytes через JSON напрямую не идут. Классическое решение —
    # base64. Покажем, как это выглядит:
    import base64
    blob = b"\x00\x01\x02\x03\xff"
    encoded = base64.b64encode(blob).decode("ascii")
    payload = json.dumps({"blob_b64": encoded})
    print(f"\n  bytes -> base64 -> JSON: {payload}")
    # Обратно:
    decoded = base64.b64decode(json.loads(payload)["blob_b64"])
    print(f"  восстановлено: {decoded!r}")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================
def main() -> None:
    """
    Прогоняет все демонстрации подряд.
    """
    print("=" * 60)
    print("JSON DEMO")
    print("=" * 60)

    # Все демонстрации, кроме файловых, работают в памяти.
    demo_dumps()
    demo_loads()

    # Для файловых примеров создаём временную папку.
    # В реальном проекте можно использовать tempfile.TemporaryDirectory().
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        demo_files(tmp_path)
        demo_json_lines(tmp_path)

    demo_errors()
    demo_default()
    demo_object_hook()
    demo_nested()
    demo_tips()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")


if __name__ == "__main__":
    main()
