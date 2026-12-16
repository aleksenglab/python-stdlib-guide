# -*- coding: utf-8 -*-
"""
====================================================================
СЕРИАЛИЗАЦИЯ, ХЕШИ И АРХИВЫ — ПОДРОБНЫЙ РАЗБОР
====================================================================

13 модулей стандартной библиотеки:

  1.  pickle    — сериализация Python-объектов (бинарная)
  2.  shelve    — постоянное хранилище dict на диске (поверх pickle)
  3.  struct    — упаковка/распаковка бинарных данных (C-подобные структуры)
  4.  hashlib   — криптографические хеши (MD5, SHA, BLAKE2)
  5.  hmac      — HMAC-подписи (подпись сообщений общим ключом)
  6.  base64    — кодирование байтов в ASCII (base64/32/16/85)
  7.  binascii  — hex ↔ байты, низкоуровневые преобразования
  8.  zlib      — сжатие DEFLATE (in-memory)
  9.  gzip      — .gz файлы (DEFLATE + заголовок)
  10. bz2       — .bz2 (bzip2)
  11. lzma      — .xz / LZMA (лучшее сжатие)
  12. zipfile   — .zip архивы (много файлов + метаданные)
  13. tarfile   — .tar / .tar.gz / .tar.bz2 / .tar.xz (POSIX-архивы)

Для каждой функции: ЧТО делает, ЗАЧЕМ нужна, КОГДА применять.

Запуск:
    python serialization_hashing.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------

import pickle
# pickle — сериализация Python-объектов в бинарный формат.
# Сохраняет ПОЧТИ любые объекты: int, str, list, dict, классы,
# функции (по ссылке), замыкания (частично) и т.д.
#
# ⚠️ БЕЗОПАСНОСТЬ: НИКОГДА не загружайте pickle из недоверенных
# источников — при десериализации может выполниться произвольный код.

import shelve
# shelve — постоянное хранилище типа dict на диске.
# Внутри использует pickle + dbm (файловая БД с ключами-строками).
# Удобно для «сохранить словарь между запусками».

import struct
# struct — упаковка/распаковка данных в C-подобные бинарные структуры.
# Формат-строка задаёт типы: 'i' (int), 'f' (float), 's' (bytes),
# '>' (big-endian), '<' (little-endian) и т.д.

import hashlib
# hashlib — криптографические хеши: MD5, SHA1, SHA256, SHA512,
# BLAKE2, SHA3, SHAKE. Односторонние функции: легко вычислить,
# невозможно обратить.

import hmac
# hmac — HMAC (Hash-based Message Authentication Code):
# подпись сообщения общим секретным ключом.
# Используется для проверки целостности и подлинности.

import base64
# base64 — кодирование бинарных данных в ASCII-строку.
# НЕ шифрование! Просто представление. Нужно для передачи
# бинаря через каналы, рассчитанные на текст (JSON, URL, email).

import binascii
# binascii — низкоуровневые преобразования: hex ↔ байты.
# Обычно хватает bytes.hex() / bytes.fromhex(), но binascii
# даёт больше контроля и работает быстрее.

import zlib
# zlib — сжатие DEFLATE (то же, что в gzip и PNG).
# В памяти: compress()/decompress().

import gzip
# gzip — файлы .gz (DEFLATE + заголовок + CRC).
# Удобный file-like API: open(), compress(), decompress().

import bz2
# bz2 — сжатие bzip2. Лучше сжимает, но медленнее zlib.

import lzma
# lzma — сжатие LZMA (форматы .xz и .lzma).
# Обычно даёт лучшее сжатие, но самое медленное.

import zipfile
# zipfile — работа с .zip архивами (много файлов + метаданные).
# Кроссплатформенно, поддерживается везде.

import tarfile
# tarfile — работа с .tar архивами (POSIX).
# Обычно комбинируется с gzip/bz2/xz: .tar.gz, .tar.bz2, .tar.xz.

from pathlib import Path
# Path — для путей.

import tempfile
# tempfile — временные файлы/директории для демо.

import os
# os — для проверки размера файлов.


class Point:
    # Класс определён на уровне модуля: pickle сохраняет ссылку на него
    # по имени, поэтому его должно быть видно при десериализации.
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"Point({self.x}, {self.y})"


# =====================================================================
# РАЗДЕЛ 1. PICKLE — СЕРИАЛИЗАЦИЯ PYTHON-ОБЪЕКТОВ
# =====================================================================

def demo_pickle() -> None:
    """
    pickle — сериализация Python-объектов в бинарный формат.

    ЗАЧЕМ:
      - Сохранить состояние программы между запусками
        (сложные структуры, объекты классов, ML-модели).
      - Передать объект между процессами (multiprocessing
        использует pickle под капотом).
      - Быстрое «сохранение» Python-специфичных данных
        (JSON не всё умеет — например, set, tuple, классы).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Только для ДОВЕРЕННЫХ данных (свои файлы, свои процессы).
      - Кеширование результатов расчётов.
      - Сохранение ML-моделей (но для них есть joblib).
      - Сохранение промежуточного состояния.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Обмен между разными языками (JSON, protobuf).
      - НЕДОВЕРЕННЫЕ источники (⚠️ RCE — выполнение кода!).

    ⚠️ КРИТИЧЕСКАЯ УЯЗВИМОСТЬ:
      pickle.loads() МОЖЕТ ВЫПОЛНИТЬ ПРОИЗВОЛЬНЫЙ КОД.
      При десериализации вызываются __reduce__() и другие
      методы, которые злоумышленник может подсунуть.
      Правило: НИКОГДА не unpickle данные, пришедшие извне
      (от пользователя, из сети, из ненадёжного файла).
      Для обмена данными используйте JSON, XML, protobuf.
    """
    print("\n" + "=" * 60)
    print("1. PICKLE")
    print("=" * 60)

    # -------------------------------------------------------------
    # СЕРИАЛИЗАЦИЯ: dumps / loads (в память)
    # -------------------------------------------------------------
    # pickle.dumps(obj, protocol=...) — Python-объект → bytes.
    # protocol — версия формата:
    #   0, 1, 2 — старые (совместимость с Python 2)
    #   3       — Python 3.0+
    #   4       — Python 3.4+ (рекомендуется для 3.4–3.7)
    #   5       — Python 3.8+ (рекомендуется, быстрее)
    # DEFAULT_PROTOCOL — текущая рекомендуемая версия.
    # HIGHEST_PROTOCOL — самая высокая доступная.

    data = {
        "name": "Иван",
        "age": 30,
        "tags": {"python", "sql"},        # set — JSON не умеет!
        "point": (3, 4),                   # tuple — JSON превратит в list
        "scores": [95, 87, 92],
        "active": True,
        "note": None,
    }

    # Сериализуем в bytes.
    raw = pickle.dumps(data)
    print(f"  dumps: {len(raw)} байт")
    print(f"  первые 40 байт: {raw[:40]!r}")

    # Десериализуем обратно.
    restored = pickle.loads(raw)
    print(f"  loads: {restored}")
    print(f"  equal to original? {restored == data}")
    # ВАЖНО: set и tuple СОХРАНЯЮТСЯ! (в отличие от JSON)
    print(f"  type of tags: {type(restored['tags']).__name__}")
    print(f"  type of point: {type(restored['point']).__name__}")

    # -------------------------------------------------------------
    # ЯВНЫЙ ПРОТОКОЛ
    # -------------------------------------------------------------
    # Более высокая версия — быстрее и компактнее, но не читается
    # старыми Python.
    raw_v5 = pickle.dumps(data, protocol=5)
    raw_v0 = pickle.dumps(data, protocol=0)
    print(f"\n  protocol=5: {len(raw_v5)} байт")
    print(f"  protocol=0: {len(raw_v0)} байт")

    # -------------------------------------------------------------
    # СЕРИАЛИЗАЦИЯ В ФАЙЛ: dump / load
    # -------------------------------------------------------------
    # dump(obj, file) — записать в открытый бинарный файл.
    # load(file)      — прочитать.
    # ВАЖНО: файл открывается в БИНАРНОМ режиме ('wb'/'rb')!

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "data.pkl"

        # Запись.
        with open(path, "wb") as f:
            pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)

        size = path.stat().st_size
        print(f"\n  записано в {path.name}: {size} байт")

        # Чтение.
        with open(path, "rb") as f:
            loaded = pickle.load(f)
        print(f"  прочитано: name={loaded['name']!r}, "
              f"tags={loaded['tags']}")

    # -------------------------------------------------------------
    # КЛАССЫ И ОБЪЕКТЫ
    # -------------------------------------------------------------
    # pickle сохраняет не только данные, но и объекты классов.
    # При десериализации нужен ДОСТУП к тому же классу
    # (по имени модуля), иначе — ошибка.
    p = Point(3, 4)
    p_bytes = pickle.dumps(p)
    p_restored = pickle.loads(p_bytes)
    print(f"\n  объект Point: {p_restored!r}")
    print(f"  type: {type(p_restored).__name__}")

    # -------------------------------------------------------------
    # ⚠️ ДЕМОНСТРАЦИЯ ОПАСНОСТИ (НЕ ДЕЛАТЬ В РЕАЛЬНОМ КОДЕ!)
    # -------------------------------------------------------------
    # Показываем, как злоумышленник может подсунуть код.
    # Мы НЕ вызываем os.system — только иллюстрация.
    class Exploit:
        """Класс, который выполнит код при unpickle."""
        def __reduce__(self):
            # __reduce__ вызывается при сериализации.
            # Возвращает (callable, args) — что вызвать при десериализации.
            # Пример «безобидной» демонстрации: вызов print.
            # В реальной атаке здесь был бы os.system("rm -rf /") и т.п.
            return (print, ("  ⚠️ ВЫПОЛНИЛСЯ ПРОИЗВОЛЬНЫЙ КОД!",))

    # Создаём «опасный» pickle (в реальной жизни его пришлёт злоумышленник).
    malicious = pickle.dumps(Exploit())
    print("\n  ⚠️ Демонстрация: unpickle может выполнить код")
    print("  (в демо вызывается безопасный print, в реальной атаке — что угодно)")
    pickle.loads(malicious)   # при десериализации вызывается print!

    # -------------------------------------------------------------
    # ПРАВИЛА БЕЗОПАСНОСТИ
    # -------------------------------------------------------------
    print("\n  ПРАВИЛА:")
    print("  1. НИКОГДА не unpickle данные от недоверенных источников.")
    print("  2. Для обмена между системами — JSON/XML/protobuf.")
    print("  3. pickle — только для СВОИХ данных (кеш, ML-модели).")
    print("  4. Для паролей/токенов — не pickle, а secrets/hashlib.")
    print("  5. Храните pickle-файлы с правами 0600 (только владелец).")


# =====================================================================
# РАЗДЕЛ 2. SHELVE — ПОСТОЯННОЕ ХРАНИЛИЩЕ DICT
# =====================================================================

def demo_shelve() -> None:
    """
    shelve — постоянное хранилище типа dict на диске.

    ЗАЧЕМ:
      - «Сохранить словарь» между запусками программы.
      - Небольшие локальные БД без SQLite.
      - Кеширование результатов (ключ → объект).
      - Прототипы: быстро и просто.

    КАК УСТРОЕНО:
      shelve использует dbm (файловая key-value БД) для хранения
      сериализованных (pickle) значений. Ключи — строки,
      значения — любые pickle-совместимые объекты.

    ОГРАНИЧЕНИЯ:
      - Ключи только строки.
      - Не транзакционная (как SQLite) — при падении может
        повредиться файл.
      - Не подходит для больших данных и многопроцессного
        доступа (нет блокировок).
      - ⚠️ Те же pickle-риски (значения — pickle).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Маленькие локальные БД, кеш, сохранение настроек.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Большие данные → SQLite.
      - Многопользовательский/многопроцессный доступ → SQLite.
      - Недоверенные данные → не shelve.
    """
    print("\n" + "=" * 60)
    print("2. SHELVE")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmp:
        # shelve.open(filename) — открыть/создать хранилище.
        # filename — базовое имя (реальные файлы могут быть
        # с суффиксами .db, .dat, .dir, .bak в зависимости от dbm).
        # flag:
        #   'c' — создать или открыть (по умолчанию).
        #   'r' — только чтение.
        #   'w' — открыть существующее для записи.
        #   'n' — создать НОВОЕ, удалить старое.
        # writeback=False (по умолчанию) — изменённые значения
        #   нужно присваивать обратно; True — кеширует в памяти
        #   (удобно, но память).

        db_path = str(Path(tmp) / "mydb")

        # ---------- Запись ----------
        with shelve.open(db_path, flag="c") as db:
            # Интерфейс — как у обычного dict.
            db["user:1"] = {"name": "Иван", "age": 30}
            db["user:2"] = {"name": "Мария", "age": 25}
            db["settings"] = {"theme": "dark", "lang": "ru"}
            db["counter"] = 0

        print(f"  создано хранилище {Path(db_path).name}*")

        # ---------- Чтение ----------
        with shelve.open(db_path, flag="r") as db:
            print(f"\n  keys: {list(db.keys())}")
            print(f"  db['user:1'] = {db['user:1']}")
            print(f"  db['settings'] = {db['settings']}")
            print(f"  'user:1' in db? {'user:1' in db}")

            # Итерация:
            for key in db:
                print(f"    {key} → {type(db[key]).__name__}")

        # ---------- Обновление ----------
        # ВАЖНО: при writeback=False (по умолчанию) нужно присваивать
        # обратно — иначе изменения вложенных объектов не сохранятся.
        with shelve.open(db_path, flag="c") as db:
            # Изменяем скалярное значение — присваивание.
            db["counter"] = db["counter"] + 1
            print(f"\n  counter после +1: {db['counter']}")

            # Изменение вложенного dict:
            settings = db["settings"]
            settings["theme"] = "light"
            db["settings"] = settings   # ← присваиваем ОБРАТНО!
            print(f"  settings после изменения: {db['settings']}")

        # ---------- Удаление ----------
        with shelve.open(db_path, flag="c") as db:
            if "user:2" in db:
                del db["user:2"]
            print(f"\n  после del: keys={list(db.keys())}")

        # ---------- writeback=True ----------
        # При writeback=True shelve кеширует значения в памяти,
        # и изменения вложенных структур сохраняются АВТОМАТИЧЕСКИ
        # при закрытии. Но: память растёт, риск потери при падении.
        with shelve.open(db_path, flag="c", writeback=True) as db:
            db["nested"] = {"a": [1, 2, 3]}
            db["nested"]["a"].append(4)   # без присваивания!
            # При закрытии with — сохранится.
        print("  writeback=True: изменения вложенных структур автосохраняются")


# =====================================================================
# РАЗДЕЛ 3. STRUCT — БИНАРНЫЕ ДАННЫЕ
# =====================================================================

def demo_struct() -> None:
    """
    struct — упаковка/распаковка бинарных структур (как в C).

    ЗАЧЕМ:
      - Чтение/запись бинарных форматов (PNG, BMP, WAV, БД).
      - Сетевые протоколы (IP-пакеты, TCP-заголовки).
      - Обмен с C/C++/железом.
      - Компактное хранение чисел (вместо текста).

    ФОРМАТ-СТРОКА:
      Порядок байт (первый символ):
        @ — native (по умолчанию)
        = — native standard
        < — little-endian
        > — big-endian
        ! — network (big-endian)

      Типы:
        b/B — signed/unsigned char (1 байт)
        h/H — short (2 байта)
        i/I — int (4 байта)
        l/L — long (4 или 8 — зависит от ОС)
        q/Q — long long (8 байт)
        f   — float (4 байта)
        d   — double (8 байт)
        s   — bytes (с числом: '10s')
        p   — Pascal-строка
        x   — padding (пропустить байт)

      Число перед типом — количество: '4i' = 4 int.
    """
    print("\n" + "=" * 60)
    print("3. STRUCT")
    print("=" * 60)

    # -------------------------------------------------------------
    # PACK / UNPACK
    # -------------------------------------------------------------
    # struct.pack(format, *values) — упаковать в bytes.
    # struct.unpack(format, buffer) — распаковать обратно в кортеж.
    # struct.calcsize(format) — размер в байтах.

    # Упаковываем int и float.
    # Формат: '<' (little-endian) + 'i' (int) + 'f' (float).
    packed = struct.pack("<if", 42, 3.14)
    print(f"  pack('<if', 42, 3.14) = {len(packed)} байт")
    print(f"  hex: {packed.hex()}")
    print(f"  calcsize: {struct.calcsize('<if')}")

    # Распаковка.
    unpacked = struct.unpack("<if", packed)
    print(f"  unpack: {unpacked}")

    # -------------------------------------------------------------
    # РАЗНЫЕ ПОРЯДКИ БАЙТ
    # -------------------------------------------------------------
    # Одно и то же число — разные байты в big/little-endian.
    n = 0x01020304
    big = struct.pack(">I", n)       # big-endian
    little = struct.pack("<I", n)    # little-endian
    print(f"\n  число 0x{n:08X}:")
    print(f"    big-endian:    {big.hex()}")
    print(f"    little-endian: {little.hex()}")

    # -------------------------------------------------------------
    # СТРОКИ ФИКСИРОВАННОЙ ДЛИНЫ
    # -------------------------------------------------------------
    # 's' — байтовая строка. '10s' — 10 байт.
    # При упаковке короткая строка дополняется нулями;
    # при распаковке возвращаются ВСЕ 10 байт (включая нули).
    s = b"hello"
    packed_s = struct.pack("10s", s)
    print(f"\n  pack('10s', b'hello') = {packed_s!r}")
    print(f"  unpack: {struct.unpack('10s', packed_s)[0]!r}")
    # Обычно нужно обрезать нули:
    clean = struct.unpack("10s", packed_s)[0].rstrip(b"\x00")
    print(f"  после rstrip('\\x00'): {clean!r}")

    # -------------------------------------------------------------
    # МНОЖЕСТВЕННЫЕ ЗНАЧЕНИЯ
    # -------------------------------------------------------------
    # '4i' — 4 int; '3f' — 3 float.
    packed_multi = struct.pack("<4i", 1, 2, 3, 4)
    unpacked_multi = struct.unpack("<4i", packed_multi)
    print(f"\n  pack('<4i', 1,2,3,4) = {packed_multi.hex()}")
    print(f"  unpack: {unpacked_multi}")

    # -------------------------------------------------------------
    # ИТЕРАТИВНАЯ РАСПАКОВКА: iter_unpack
    # -------------------------------------------------------------
    # Если в буфере МНОГО записей одного формата —
    # struct.iter_unpack(format, buffer) — итератор кортежей.
    # Удобно для чтения массивов.
    data = struct.pack("<3i", 10, 20, 30)
    print(f"\n  iter_unpack('<3i'): {list(struct.iter_unpack('<i', data))}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ЗАГОЛОВОК PNG
    # -------------------------------------------------------------
    # PNG-файл начинается с 8-байтовой подписи:
    #   b'\\x89PNG\\r\\n\\x1a\\n' — сигнатура.
    # Затем идут chunks: length (4 байта, big-endian),
    # type (4 байта ASCII), data, CRC (4 байта).
    # struct позволяет читать такие заголовки.

    # Имитируем заголовок chunk'а PNG (IHDR).
    chunk_length = 13               # длина данных IHDR
    chunk_type = b"IHDR"
    # IHDR данные: width(4) + height(4) + bit_depth(1) + ...
    ihdr_data = struct.pack(">II5B", 1920, 1080, 8, 2, 0, 0, 0)

    # Собираем «chunk» — 4 (length) + 4 (type) + 13 (data).
    chunk = struct.pack(">I4s", chunk_length, chunk_type) + ihdr_data
    print(f"\n  PNG IHDR chunk:")
    print(f"    length: {struct.unpack('>I', chunk[:4])[0]}")
    print(f"    type:   {chunk[4:8]!r}")
    w, h = struct.unpack(">II", chunk[8:16])
    print(f"    размер: {w}x{h}")


# =====================================================================
# РАЗДЕЛ 4. HASHLIB — КРИПТОГРАФИЧЕСКИЕ ХЕШИ
# =====================================================================

def demo_hashlib() -> None:
    """
    hashlib — криптографические хеш-функции.

    ЗАЧЕМ:
      - Проверка целостности (контрольные суммы файлов).
      - Хранение паролей (через соль и медленные функции!).
      - Уникальные идентификаторы (content-addressed storage).
      - HMAC-подписи (см. следующий раздел).
      - Дедупликация (хеш содержимого).

    ЧТО ТАКОЕ ХЕШ:
      Функция h = hash(data):
        - быстрая (для SHA256 — миллионы хешей в секунду);
        - детерминированная (одинаковый вход → одинаковый выход);
        - лавинная (малейшее изменение входа → совершенно другой хеш);
        - односторонняя (из хеша нельзя восстановить вход).

    АЛГОРИТМЫ (по состоянию на 2026):
      MD5      — сломан, не для криптографии. Только для совместимости
                 и внутренних контрольных сумм.
      SHA1     — сломан (коллизии), не для криптографии.
      SHA256   — надёжный, стандарт. Используйте.
      SHA512   — надёжный, длиннее.
      SHA3-*   — современный стандарт (Keccak), надёжный.
      BLAKE2   — очень быстрый, криптостойкий, встроен.
      SHAKE    — XOF (переменная длина выхода).

    ⚠️ ВАЖНО ДЛЯ ПАРОЛЕЙ:
      SHA256 — БЫСТРЫЙ. Это ПЛОХО для паролей (перебор).
      Для паролей используйте медленные функции:
        - hashlib.scrypt() — встроен в stdlib.
        - hashlib.pbkdf2_hmac() — встроен в stdlib.
        - bcrypt / argon2 (сторонние) — ещё лучше.
      Соль (salt) — случайные данные, добавляемые к паролю,
      чтобы радужные таблицы не работали.
    """
    print("\n" + "=" * 60)
    print("4. HASHLIB")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОСТОЕ ХЕШИРОВАНИЕ
    # -------------------------------------------------------------
    # hashlib.new(algo, data) — создать хеш-объект.
    # hashlib.sha256(data) — то же для конкретного алгоритма.
    # .hexdigest() — hex-строка (для отображения).
    # .digest()    — bytes (для бинарного использования).

    data = b"hello world"
    h = hashlib.sha256(data)
    print(f"  sha256('hello world'):")
    print(f"    hexdigest: {h.hexdigest()}")
    print(f"    digest:    {h.digest()!r}")

    # Доступные алгоритмы:
    print(f"\n  algorithms_guaranteed: {sorted(hashlib.algorithms_guaranteed)}")

    # -------------------------------------------------------------
    # ПРОГРЕССИВНОЕ ХЕШИРОВАНИЕ (большие файлы)
    # -------------------------------------------------------------
    # Для больших данных не грузим всё в память — передаём
    # кусками через .update().
    h = hashlib.sha256()
    for chunk in [b"hello ", b"world", b"!"]:
        h.update(chunk)
    print(f"\n  progressive sha256: {h.hexdigest()}")

    # Хеш файла без загрузки целиком:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "big.bin"
        path.write_bytes(b"x" * 100_000)

        h = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(8192):    # по 8 КБ
                h.update(chunk)
        print(f"  sha256 файла 100KB: {h.hexdigest()[:32]}...")

    # -------------------------------------------------------------
    # СРАВНЕНИЕ АЛГОРИТМОВ
    # -------------------------------------------------------------
    print("\n  хеши одной строки разными алгоритмами:")
    for algo in ["md5", "sha1", "sha256", "sha512"]:
        # hashlib.new(algo) — универсальный конструктор.
        h = hashlib.new(algo, b"hello")
        print(f"    {algo:8}: {h.hexdigest()[:40]}...")

    # -------------------------------------------------------------
    # BLAKE2 — быстрая и криптостойкая альтернатива
    # -------------------------------------------------------------
    # BLAKE2b (64 байта) и BLAKE2s (32 байта) — быстрее SHA
    # и не уступают в стойкости.
    h = hashlib.blake2b(b"hello")
    print(f"\n  blake2b: {h.hexdigest()[:40]}...")

    # -------------------------------------------------------------
    # SHAKE — XOF (переменная длина выхода)
    # -------------------------------------------------------------
    # shaKE128/256 — могут дать выход ЛЮБОЙ длины.
    # .hexdigest(length) — указать длину в байтах.
    h = hashlib.shake_128(b"hello")
    print(f"\n  shake_128(16 байт): {h.hexdigest(16)}")

    # -------------------------------------------------------------
    # ХЕШИРОВАНИЕ ПАРОЛЕЙ (ПРАВИЛЬНО!)
    # -------------------------------------------------------------
    # ⚠️ НЕ используйте sha256(password) — слишком быстро!
    # Для паролей — медленные функции с солью.
    import secrets

    password = b"my_strong_password"

    # ---------- Вариант 1: pbkdf2_hmac ----------
    # PBKDF2 (RFC 2898) — стандартная медленная функция.
    # hashlib.pbkdf2_hmac(hash_name, password, salt, iterations)
    # iterations — число итераций (больше = медленнее = безопаснее).
    # Рекомендация OWASP (2023+): SHA256 + 600_000 итераций.
    salt = secrets.token_bytes(16)   # 16 случайных байт
    iterations = 600_000

    import time
    t0 = time.perf_counter()
    hashed = hashlib.pbkdf2_hmac("sha256", password, salt, iterations)
    elapsed = time.perf_counter() - t0
    print(f"\n  pbkdf2_hmac (sha256, {iterations} итераций):")
    print(f"    результат: {hashed.hex()}")
    print(f"    время:     {elapsed:.3f} сек (должно быть медленно!)")

    # Для хранения: salt + hash (iterations тоже сохраняем).
    stored = salt + hashed
    print(f"    для хранения: salt + hash = {len(stored)} байт")

    # Проверка пароля: пересчитать с той же солью.
    def verify(password: bytes, stored: bytes) -> bool:
        salt = stored[:16]
        expected = stored[16:]
        actual = hashlib.pbkdf2_hmac("sha256", password, salt, iterations)
        # Сравнение за постоянное время — см. hmac.compare_digest ниже!
        return hmac.compare_digest(actual, expected)

    print(f"    verify('my_strong_password') = {verify(b'my_strong_password', stored)}")
    print(f"    verify('wrong') = {verify(b'wrong', stored)}")

    # ---------- Вариант 2: scrypt ----------
    # scrypt — ещё медленнее и требовательнее к памяти.
    # Хорошая альтернатива PBKDF2.
    # n — параметр стоимости (2**14 = 16384), r, p — другие.
    salt2 = secrets.token_bytes(16)
    hashed2 = hashlib.scrypt(
        password, salt=salt2,
        n=16384, r=8, p=1,
        dklen=32,
    )
    print(f"\n  scrypt:")
    print(f"    результат: {hashed2.hex()[:40]}...")
    print("    рекомендуется для новых систем (лучше PBKDF2)")

    # -------------------------------------------------------------
    # ПРАВИЛА БЕЗОПАСНОСТИ
    # -------------------------------------------------------------
    print("\n  ПРАВИЛА:")
    print("  1. НЕ используйте MD5/SHA1 для криптографии (сломаны).")
    print("  2. Для паролей — ТОЛЬКО медленные функции (scrypt/pbkdf2).")
    print("  3. Всегда используйте СОЛЬ (salt) — случайные данные.")
    print("  4. Сравнивайте хеши через hmac.compare_digest (constant-time).")
    print("  5. iterations / n — настраивайте так, чтобы проверка")
    print("     занимала ~0.3–1 сек на вашем железе.")
    print("  6. Не храните пароли в открытом виде — только хеши+соли.")


# =====================================================================
# РАЗДЕЛ 5. HMAC — ПОДПИСИ СООБЩЕНИЙ
# =====================================================================

def demo_hmac() -> None:
    """
    hmac — HMAC (Hash-based Message Authentication Code).

    ЗАЧЕМ:
      - Проверить, что сообщение не изменено.
      - Подписать сообщение общим секретным ключом.
      - Проверить подлинность (сообщение от того, у кого ключ).

    ЧЕМ ОТЛИЧАЕТСЯ ОТ ПРОСТОГО ХЕША:
      - Хеш: h = hash(message) — любой может вычислить.
      - HMAC: h = HMAC(key, message) — только владелец ключа может
        создать и проверить подпись.

    ГДЕ ПРИМЕНЯЕТСЯ:
      - JWT (JSON Web Tokens) — подпись HS256.
      - Webhook-подписи (Stripe, GitHub).
      - Сессии, cookies.
      - API-аутентификация.

    ВАЖНО:
      - hmac.compare_digest(a, b) — сравнение за постоянное время.
        Обычное `a == b` уязвимо к timing-атаке (по времени ответа
        можно узнать, сколько байт совпало).
    """
    print("\n" + "=" * 60)
    print("5. HMAC")
    print("=" * 60)

    # -------------------------------------------------------------
    # СОЗДАНИЕ HMAC
    # -------------------------------------------------------------
    # hmac.new(key, msg, digestmod) — создать HMAC-объект.
    # key — секретный ключ (bytes).
    # msg — сообщение (bytes).
    # digestmod — алгоритм хеша ('sha256', hashlib.sha256 и т.д.).

    import secrets

    # Секретный ключ (в реальной системе — из безопасного хранилища,
    # НЕ в коде!).
    key = secrets.token_bytes(32)   # 256 бит
    message = b"Important message"

    # Подпись.
    mac = hmac.new(key, message, hashlib.sha256)
    signature = mac.hexdigest()
    print(f"  key (hex):     {key.hex()[:32]}...")
    print(f"  message:       {message!r}")
    print(f"  signature:     {signature}")

    # -------------------------------------------------------------
    # ПРОВЕРКА ПОДПИСИ
    # -------------------------------------------------------------
    # Пересчитать HMAC с тем же ключом и сравнить.
    # ВАЖНО: сравнение — через hmac.compare_digest, а не ==!

    def verify(key: bytes, message: bytes, expected_signature: str) -> bool:
        """Проверить подпись сообщения."""
        mac = hmac.new(key, message, hashlib.sha256)
        actual = mac.hexdigest()
        # compare_digest — за постоянное время (защита от timing-атак).
        return hmac.compare_digest(actual, expected_signature)

    print(f"\n  verify(правильные данные) = {verify(key, message, signature)}")
    print(f"  verify(изменённое сообщение) = {verify(key, b'Changed message', signature)}")
    print(f"  verify(другой ключ) = {verify(secrets.token_bytes(32), message, signature)}")

    # -------------------------------------------------------------
    # PROGRESSIVE HMAC (большие сообщения)
    # -------------------------------------------------------------
    # hmac.update(data) — обновлять по кускам.
    h = hmac.new(key, digestmod=hashlib.sha256)
    h.update(b"Important ")
    h.update(b"message")
    print(f"\n  progressive HMAC: {h.hexdigest()}")
    print(f"  совпадает: {h.hexdigest() == signature}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: WEBHOOK
    # -------------------------------------------------------------
    # Многие сервисы (Stripe, GitHub, Telegram) подписывают webhook'и
    # через HMAC. Пример проверки:
    webhook_secret = b"webhook_secret_key"
    webhook_body = b'{"event": "payment.succeeded", "amount": 100}'

    # Сервер присылает подпись в заголовке.
    received_signature = hmac.new(
        webhook_secret, webhook_body, hashlib.sha256
    ).hexdigest()

    # Наша проверка.
    expected = hmac.new(
        webhook_secret, webhook_body, hashlib.sha256
    ).hexdigest()

    if hmac.compare_digest(received_signature, expected):
        print("\n  webhook: подпись валидна — обрабатываем событие")
    else:
        print("\n  webhook: ПОДПИСЬ НЕВАЛИДНА — отклоняем!")

    # -------------------------------------------------------------
    # hmac.compare_digest — почему это важно
    # -------------------------------------------------------------
    # Обычное `a == b` в Python может завершиться раньше, если
    # первые байты не совпали. По времени ответа можно определить,
    # сколько байт угадали, и перебрать подпись посимвольно.
    # compare_digest всегда сравнивает ВСЕ байты — время
    # не зависит от результата.
    print("\n  hmac.compare_digest — constant-time сравнение")
    print("  Защищает от timing-атак на подписи.")
    print("  ВСЕГДА используйте его для сравнения хешей/подписей!")


# =====================================================================
# РАЗДЕЛ 6. BASE64 — КОДИРОВАНИЕ В ASCII
# =====================================================================

def demo_base64() -> None:
    """
    base64 — кодирование байтов в ASCII-символы.

    ⚠️ ЭТО НЕ ШИФРОВАНИЕ! Это простое представление.
       Любой может декодировать. Не используйте для секретов!

    ЗАЧЕМ:
      - Передать бинарные данные через канал, рассчитанный на текст:
        - JSON (там только текст).
        - URL (спецсимволы ломают).
        - Email (только ASCII в старых системах).
        - HTML/CSS (data URI).
      - Встроить картинку в HTML/CSS (data:image/png;base64,...).
      - Кодировать в JWT (header + payload + signature).

    КАК РАБОТАЕТ:
      - 3 байта (24 бита) → 4 ASCII-символа (6 бит каждый).
      - Размер растёт примерно на 33%.
      - Алфавит: A-Z, a-z, 0-9, +, / (и = для padding).
      - URL-safe вариант: - и _ вместо + и / (base64url).
    """
    print("\n" + "=" * 60)
    print("6. BASE64")
    print("=" * 60)

    # -------------------------------------------------------------
    # БАЗОВОЕ КОДИРОВАНИЕ
    # -------------------------------------------------------------
    # base64.b64encode(bytes) — закодировать в base64.
    # base64.b64decode(string) — декодировать.
    # Возвращает bytes (не str!).
    original = b"Hello, base64!"
    encoded = base64.b64encode(original)
    decoded = base64.b64decode(encoded)

    print(f"  original: {original!r}")
    print(f"  encoded:  {encoded!r}")
    print(f"  decoded:  {decoded!r}")
    print(f"  размер:   было {len(original)}, стало {len(encoded)} байт "
          f"(+{len(encoded) - len(original)})")

    # -------------------------------------------------------------
    # СТРОКИ (str) vs БАЙТЫ (bytes)
    # -------------------------------------------------------------
    # base64 работает с БАЙТАМИ.
    # Если у вас строка — сначала encode('utf-8') в bytes,
    # а после decode — обратно в строку.
    text = "Привет, мир!"   # кириллица!
    encoded = base64.b64encode(text.encode("utf-8"))
    print(f"\n  кириллица: {text!r}")
    print(f"  encoded:   {encoded.decode('ascii')!r}")
    decoded = base64.b64decode(encoded).decode("utf-8")
    print(f"  decoded:   {decoded!r}")

    # -------------------------------------------------------------
    # URL-SAFE BASE64 (base64url)
    # -------------------------------------------------------------
    # В URL символы '+' и '/' могут конфликтовать (URL-encoding).
    # base64url использует '-' и '_' вместо них.
    # Это стандарт в JWT (JSON Web Tokens).
    data = b"\xff\xfe\xfd\x00\x01\x02"
    standard = base64.b64encode(data)
    urlsafe = base64.urlsafe_b64encode(data)
    print(f"\n  стандарт: {standard!r}")
    print(f"  urlsafe:  {urlsafe!r}")
    # Декодирование — обратное.
    print(f"  urlsafe_b64decode: {base64.urlsafe_b64decode(urlsafe)!r}")

    # -------------------------------------------------------------
    # ДРУГИЕ ВАРИАНТЫ
    # -------------------------------------------------------------
    # base64.b32encode / b32decode — base32 (только A-Z, 2-7).
    # base64.b16encode / b16decode — hex (base16).
    # base64.b85encode / b85decode — base85 (компактнее, но реже).
    # base64.a85encode / a85decode — ASCII85.
    print("\n  другие кодировки:")
    print(f"    b32encode: {base64.b32encode(b'hi').decode()!r}")
    print(f"    b16encode: {base64.b16encode(b'hi').decode()!r}")
    print(f"    b85encode: {base64.b85encode(b'hi').decode()!r}")
    print(f"    a85encode: {base64.a85encode(b'hi').decode()!r}")

    # -------------------------------------------------------------
    # ВАЛИДАЦИЯ
    # -------------------------------------------------------------
    # base64.b64decode(data, validate=True) — строгая валидация.
    # Без validate=True молча пропускает неверные символы.
    try:
        base64.b64decode(b"not_valid_base64!!!", validate=True)
    except Exception as exc:
        print(f"\n  validate=True: {type(exc).__name__}: {exc}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: DATA URI
    # -------------------------------------------------------------
    # В HTML/CSS можно встроить картинку как data:image/png;base64,...
    # Так делают для маленьких иконок.
    fake_png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 20
    data_uri = "data:image/png;base64," + base64.b64encode(fake_png).decode()
    print(f"\n  data URI: {data_uri[:80]}...")

    # -------------------------------------------------------------
    # ВАЖНО ПОМНИТЬ
    # -------------------------------------------------------------
    print("\n  ВАЖНО:")
    print("  1. base64 — НЕ шифрование. Любой декодирует.")
    print("  2. Размер растёт на ~33%.")
    print("  3. Для URL — используйте urlsafe_b64encode.")
    print("  4. Для секретов — шифрование (не base64!).")
    print("  5. JSON не умеет bytes → base64 — стандартный способ.")


# =====================================================================
# РАЗДЕЛ 7. BINASCII — HEX И БАЙТЫ
# =====================================================================

def demo_binascii() -> None:
    """
    binascii — низкоуровневые преобразования байтов.

    Обычно хватает методов bytes.hex() / bytes.fromhex(),
    но binascii:
      - Быстрее.
      - Даёт больше контроля (например, с префиксами).
      - Работает со «смешанными» операциями.

    ФУНКЦИИ:
      hexlify(data)      — bytes → hex-bytes.
      unhexlify(hex_str) — hex-bytes → bytes.
      b2a_base64(data)   — bytes → base64 (одной функцией).
      a2b_base64(str)    — base64 → bytes.
      crc32(data)        — контрольная сумма CRC32.
    """
    print("\n" + "=" * 60)
    print("7. BINASCII")
    print("=" * 60)

    data = b"hello"

    # -------------------------------------------------------------
    # HEX
    # -------------------------------------------------------------
    # binascii.hexlify(data) — bytes → hex-bytes.
    # Эквивалент: data.hex().encode('ascii') или bytes.hex().
    hex_bytes = binascii.hexlify(data)
    print(f"  hexlify(b'hello') = {hex_bytes!r}")
    print(f"  .decode():        {hex_bytes.decode()!r}")

    # Обратно.
    original = binascii.unhexlify(hex_bytes)
    print(f"  unhexlify:        {original!r}")

    # Для сравнения: методы bytes.
    print(f"\n  bytes.hex():      {data.hex()!r}")
    print(f"  bytes.fromhex():  {bytes.fromhex(data.hex())!r}")

    # -------------------------------------------------------------
    # BASE64 (функции binascii — реже используются)
    # -------------------------------------------------------------
    # binascii.b2a_base64(data) — bytes → base64 + '\n' на конце!
    # (в отличие от base64.b64encode — без '\n').
    b64 = binascii.b2a_base64(data)
    print(f"\n  b2a_base64: {b64!r}  (с \\n на конце!)")
    print(f"  a2b_base64: {binascii.a2b_base64(b64)!r}")

    # -------------------------------------------------------------
    # CRC32 — контрольная сумма
    # -------------------------------------------------------------
    # binascii.crc32(data) — 32-битная контрольная сумма.
    # НЕ криптографическая! Только для обнаружения случайных
    # ошибок (например, в ZIP, PNG).
    # Для защиты от злонамеренных изменений — hashlib.
    crc = binascii.crc32(data)
    print(f"\n  crc32(b'hello') = {crc:#010x}  ({crc})")
    # Формат: 8 hex-цифр.
    print(f"  hex: {crc:08x}")

    # CRC32b (другая реализация).
    crc2 = binascii.crc32(b"world")
    print(f"  crc32(b'world') = {crc2:08x}")

    # -------------------------------------------------------------
    # ПРАКТИЧЕСКИЙ ПРИМЕР: ВАЛИДАЦИЯ HEX-СТРОК
    # -------------------------------------------------------------
    # Иногда нужно проверить, что строка — валидный hex.
    def is_valid_hex(s: str) -> bool:
        try:
            binascii.unhexlify(s)
            return True
        except (binascii.Error, ValueError):
            return False

    print(f"\n  is_valid_hex('deadbeef') = {is_valid_hex('deadbeef')}")
    print(f"  is_valid_hex('xyz') = {is_valid_hex('xyz')}")


# =====================================================================
# РАЗДЕЛ 8. ZLIB — СЖАТИЕ DEFLATE
# =====================================================================

def demo_zlib() -> None:
    """
    zlib — сжатие DEFLATE (то же, что в gzip, PNG, zip).

    ЗАЧЕМ:
      - Сжать данные в памяти перед отправкой/сохранением.
      - Распаковать данные (PNG-картинки, HTTP-ответы с
        Content-Encoding: deflate).
      - Компактное хранение.

    УРОВНИ СЖАТИЯ (level):
      0     — без сжатия (только контейнер).
      1     — самое быстрое, слабое сжатие.
      6     — баланс (по умолчанию).
      9     — самое медленное, лучшее сжатие.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - В памяти: compress()/decompress().
      - Потоково: compressobj()/decompressobj().
      - Файлы: gzip (см. следующий раздел) — использует zlib.
    """
    print("\n" + "=" * 60)
    print("8. ZLIB")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОСТОЕ СЖАТИЕ В ПАМЯТИ
    # -------------------------------------------------------------
    # zlib.compress(data, level=-1) — сжать bytes.
    # level=-1 — значение по умолчанию (6).
    # zlib.decompress(data) — распаковать.
    data = b"Hello world! " * 100   # 1300 байт повторяющегося текста
    print(f"  исходный размер: {len(data)} байт")

    compressed = zlib.compress(data)
    print(f"  сжатый (level=6): {len(compressed)} байт "
          f"({len(compressed) / len(data) * 100:.1f}%)")

    # Распаковка.
    decompressed = zlib.decompress(compressed)
    print(f"  распаковано:     {len(decompressed)} байт")
    print(f"  совпадает:       {decompressed == data}")

    # -------------------------------------------------------------
    # РАЗНЫЕ УРОВНИ СЖАТИЯ
    # -------------------------------------------------------------
    print("\n  уровни сжатия:")
    for level in [0, 1, 6, 9]:
        compressed = zlib.compress(data, level=level)
        ratio = len(compressed) / len(data) * 100
        print(f"    level={level}: {len(compressed):4} байт ({ratio:.1f}%)")

    # -------------------------------------------------------------
    # ПОТОКОВОЕ СЖАТИЕ (большие данные)
    # -------------------------------------------------------------
    # Для больших данных — compressobj()/decompressobj():
    # обрабатываем по кускам, не грузим всё в память.
    compressor = zlib.compressobj(level=6)
    chunks = []
    for i in range(100):
        piece = f"строка {i} ".encode()
        chunks.append(compressor.compress(piece))
    chunks.append(compressor.flush())   # завершить поток
    compressed_stream = b"".join(chunks)
    print(f"\n  потоковое сжатие: {len(compressed_stream)} байт")

    # -------------------------------------------------------------
    # ВАЖНО: zlib vs gzip
    # -------------------------------------------------------------
    # zlib.compress(data)    — просто deflate-поток (без заголовка).
    # gzip.compress(data)    — gzip-формат (с заголовком и CRC).
    #
    # Для передачи по HTTP — deflate (zlib).
    # Для файлов .gz — gzip.
    # Для PNG-картинок — deflate с zlib-заголовком.

    print("\n  zlib — «сырой» DEFLATE, без заголовка.")
    print("  gzip — то же + заголовок + CRC (файлы .gz).")
    print("  PNG использует zlib.decompress для IDAT-чанков.")


# =====================================================================
# РАЗДЕЛ 9. GZIP — ФАЙЛЫ .GZ
# =====================================================================

def demo_gzip() -> None:
    """
    gzip — сжатие в формате .gz (DEFLATE + заголовок + CRC32).

    ЗАЧЕМ:
      - Файлы .gz (логи, дампы, бэкапы).
      - Сжатие больших файлов без загрузки в память.
      - Стандартный формат (поддерживается везде: gunzip, 7zip).

    ЧЕМ ОТЛИЧАЕТСЯ ОТ ZLIB:
      - gzip добавляет заголовок (10+ байт) и CRC32.
      - Восстановить можно, зная только .gz-файл (имя, время).
      - Немного больше размер, зато стандартный формат файла.
    """
    print("\n" + "=" * 60)
    print("9. GZIP")
    print("=" * 60)

    data = b"Hello gzip! " * 1000

    # -------------------------------------------------------------
    # СЖАТИЕ В ПАМЯТИ
    # -------------------------------------------------------------
    # gzip.compress(data, compresslevel=9) — сжать bytes.
    # gzip.decompress(data) — распаковать.
    compressed = gzip.compress(data)
    print(f"  compress: {len(data)} → {len(compressed)} байт")

    decompressed = gzip.decompress(compressed)
    print(f"  decompress: {len(decompressed)} байт")
    print(f"  совпадает: {decompressed == data}")

    # -------------------------------------------------------------
    # ФАЙЛЫ .GZ
    # -------------------------------------------------------------
    # gzip.open(filename, mode) — открыть .gz как обычный файл.
    # Режимы: 'rt' (text), 'rb' (binary), 'wt', 'wb'.
    # Автоматически сжимает/распаковывает при чтении/записи!
    with tempfile.TemporaryDirectory() as tmp:
        gz_path = Path(tmp) / "data.txt.gz"

        # Запись в .gz.
        with gzip.open(gz_path, "wt", encoding="utf-8") as f:
            f.write("Первая строка\n")
            f.write("Вторая строка\n")
            f.write("Третья строка\n")

        print(f"\n  записан {gz_path.name}: {gz_path.stat().st_size} байт")

        # Чтение.
        with gzip.open(gz_path, "rt", encoding="utf-8") as f:
            content = f.read()
        print(f"  прочитано: {content!r}")

        # Построчно:
        with gzip.open(gz_path, "rt", encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                print(f"    строка {i}: {line.rstrip()}")

        # -------------------------------------------------------------
        # ПОТОКОВОЕ СЖАТИЕ (большие файлы)
        # -------------------------------------------------------------
        # gzip.GzipFile или gzip.open(filename, 'wb')
        # с методом write() по кускам — для очень больших файлов.
        big_gz = Path(tmp) / "big.gz"
        with gzip.open(big_gz, "wb") as f:
            for i in range(1000):
                f.write(f"строка {i}\n".encode())
        print(f"\n  big.gz: {big_gz.stat().st_size} байт "
              f"(1000 строк сжаты)")

    # -------------------------------------------------------------
    # ВАЖНО: gzip не для случая «уже сжатые данные»
    # -------------------------------------------------------------
    # Если данные уже сжаты (JPEG, PNG, MP3, ZIP), gzip их
    # не сожмёт (иногда даже увеличит). Сжимайте только
    # «сырые» данные (текст, CSV, JSON, логи).
    print("\n  gzip не сжимает уже сжатые данные (JPEG, PNG, ZIP).")


# =====================================================================
# РАЗДЕЛ 10. BZ2 — ФОРМАТ .BZ2
# =====================================================================

def demo_bz2() -> None:
    """
    bz2 — сжатие bzip2 (формат .bz2).

    ХАРАКТЕРИСТИКИ:
      - Лучше сжимает, чем gzip/zlib.
      - Медленнее (в 2-3 раза).
      - Больше памяти.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Долгосрочное хранение (архивы, бэкапы).
      - Когда размер важнее скорости.
      - Данные с повторяющимися паттернами.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Быстрая обработка / потоковые данные.
      - Уже сжатые данные.
    """
    print("\n" + "=" * 60)
    print("10. BZ2")
    print("=" * 60)

    data = b"Hello bz2! " * 1000

    # -------------------------------------------------------------
    # В ПАМЯТИ
    # -------------------------------------------------------------
    # bz2.compress(data, compresslevel=9) — сжать.
    # bz2.decompress(data) — распаковать.
    # compresslevel: 1–9 (по умолчанию 9 — лучшее сжатие).
    compressed = bz2.compress(data)
    print(f"  compress: {len(data)} → {len(compressed)} байт")
    print(f"  decompress: {len(bz2.decompress(compressed))} байт")

    # Сравнение с zlib/gzip.
    import zlib, gzip
    print(f"\n  сравнение сжатия (1000 × 'Hello bz2! '):")
    print(f"    zlib: {len(zlib.compress(data))} байт")
    print(f"    gzip: {len(gzip.compress(data))} байт")
    print(f"    bz2:  {len(compressed)} байт")

    # -------------------------------------------------------------
    # ФАЙЛЫ .BZ2
    # -------------------------------------------------------------
    # bz2.open(filename, mode) — открыть как обычный файл.
    with tempfile.TemporaryDirectory() as tmp:
        bz_path = Path(tmp) / "data.txt.bz2"

        with bz2.open(bz_path, "wt", encoding="utf-8") as f:
            f.write("строка 1\nстрока 2\n")

        with bz2.open(bz_path, "rt", encoding="utf-8") as f:
            print(f"\n  bz2 прочитано: {f.read()!r}")


# =====================================================================
# РАЗДЕЛ 11. LZMA — ФОРМАТ .XZ / LZMA
# =====================================================================

def demo_lzma() -> None:
    """
    lzma — сжатие LZMA (формат .xz и .lzma).

    ХАРАКТЕРИСТИКИ:
      - Обычно ЛУЧШЕЕ сжатие среди stdlib.
      - Самое медленное.
      - Больше всего памяти.
      - Стандарт де-факто для архивов Linux (7z, xz).

    ФОРМАТЫ:
      - FORMAT_XZ     — современный (по умолчанию), .xz.
      - FORMAT_ALONE  — старый .lzma.
      - FORMAT_RAW    — без заголовка (нужны фильтры).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Долгосрочные архивы.
      - Когда размер критичен.
      - Большие однородные данные.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Частые операции сжатия/распаковки.
      - Маленькие файлы (оверхед).
    """
    print("\n" + "=" * 60)
    print("11. LZMA")
    print("=" * 60)

    data = b"Hello lzma! " * 1000

    # -------------------------------------------------------------
    # В ПАМЯТИ
    # -------------------------------------------------------------
    # lzma.compress(data, format=FORMAT_XZ, preset=6) — сжать.
    # preset: 0–9 (по умолчанию 6). 9 — максимум.
    compressed = lzma.compress(data)
    print(f"  compress: {len(data)} → {len(compressed)} байт")
    print(f"  decompress: {len(lzma.decompress(compressed))} байт")

    # Сравнение всех трёх.
    import zlib, gzip, bz2
    print(f"\n  сравнение сжатия:")
    print(f"    zlib: {len(zlib.compress(data))} байт")
    print(f"    gzip: {len(gzip.compress(data))} байт")
    print(f"    bz2:  {len(bz2.compress(data))} байт")
    print(f"    lzma: {len(compressed)} байт")

    # -------------------------------------------------------------
    # ФАЙЛЫ .XZ
    # -------------------------------------------------------------
    # lzma.open(filename, mode) — открыть .xz как обычный файл.
    with tempfile.TemporaryDirectory() as tmp:
        xz_path = Path(tmp) / "data.txt.xz"

        with lzma.open(xz_path, "wt", encoding="utf-8") as f:
            f.write("строка 1\nстрока 2\n")

        with lzma.open(xz_path, "rt", encoding="utf-8") as f:
            print(f"\n  xz прочитано: {f.read()!r}")

    # -------------------------------------------------------------
    # ВЫБОР АЛГОРИТМА
    # -------------------------------------------------------------
    print("\n  выбор сжатия:")
    print("    zlib:  быстро, среднее сжатие (in-memory, HTTP)")
    print("    gzip:  быстро, стандартный формат (файлы .gz)")
    print("    bz2:   медленнее, лучше (файлы .bz2)")
    print("    lzma:  самый медленный, лучшее сжатие (.xz)")


# =====================================================================
# РАЗДЕЛ 12. ZIPFILE — АРХИВЫ .ZIP
# =====================================================================

def demo_zipfile() -> None:
    """
    zipfile — работа с .zip архивами.

    ЗАЧЕМ:
      - Упаковать несколько файлов в один архив.
      - Распаковать .zip (кроссплатформенно).
      - Прочитать содержимое без распаковки (in-memory).
      - Создать архивы программно (дистрибутивы, бэкапы).

    ОСОБЕННОСТИ:
      - Кроссплатформенно (Windows, Linux, macOS).
      - Поддерживает сжатие: ZIP_STORED (без сжатия),
        ZIP_DEFLATED (DEFLATE, по умолчанию),
        ZIP_BZIP2, ZIP_LZMA.
      - Хранит метаданные: имя, размер, CRC, дата, комментарии.
      - Шифрование (пароль) в stdlib — СЛАБОЕ (legacy).
        Для безопасности используйте pyzipper (сторонний).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Кроссплатформенные архивы.
      - Документы Office (xlsx, docx — это zip).
      - JAR (Java), APK (Android) — тоже zip.
    """
    print("\n" + "=" * 60)
    print("12. ZIPFILE")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmp:
        # Создаём тестовые файлы.
        source_dir = Path(tmp) / "source"
        source_dir.mkdir()
        (source_dir / "file1.txt").write_text("hello", encoding="utf-8")
        (source_dir / "file2.txt").write_text("world", encoding="utf-8")
        (source_dir / "sub").mkdir()
        (source_dir / "sub" / "file3.txt").write_text("nested", encoding="utf-8")

        zip_path = Path(tmp) / "archive.zip"

        # -------------------------------------------------------------
        # СОЗДАНИЕ АРХИВА
        # -------------------------------------------------------------
        # zipfile.ZipFile(path, mode='w') — открыть/создать архив.
        # mode:
        #   'r' — читать.
        #   'w' — создать (перезапишет).
        #   'a' — добавить в существующий.
        #   'x' — создать, ошибка если существует.
        # compression — метод сжатия.
        #   ZIP_STORED (без сжатия — для уже сжатых данных).
        #   ZIP_DEFLATED (DEFLATE — по умолчанию, обычно лучший выбор).
        #   ZIP_BZIP2, ZIP_LZMA.

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            # write(filename, arcname) — добавить файл.
            # filename — путь на диске.
            # arcname — имя внутри архива (по умолчанию — basename).
            zf.write(source_dir / "file1.txt", arcname="file1.txt")
            zf.write(source_dir / "file2.txt", arcname="file2.txt")
            zf.write(source_dir / "sub" / "file3.txt", arcname="sub/file3.txt")

            # writestr(arcname, data) — добавить «виртуальный» файл
            # из строки/байт (без реального файла на диске).
            zf.writestr("README.txt", "Это архив-демо\n")

        print(f"  создан архив: {zip_path.name}")
        print(f"  размер: {zip_path.stat().st_size} байт")

        # -------------------------------------------------------------
        # ЧТЕНИЕ АРХИВА
        # -------------------------------------------------------------
        # ZipFile(path, 'r') — открыть для чтения.
        with zipfile.ZipFile(zip_path, "r") as zf:
            # namelist() — список файлов в архиве.
            print(f"\n  содержимое: {zf.namelist()}")

            # infolist() — метаданные каждого файла.
            print("\n  метаданные:")
            for info in zf.infolist():
                print(f"    {info.filename:20} "
                      f"size={info.file_size:4} "
                      f"compressed={info.compress_size:4} "
                      f"date={info.date_time[0]}-{info.date_time[1]:02d}-{info.date_time[2]:02d}")

            # read(name) — прочитать содержимое файла как bytes.
            content = zf.read("file1.txt")
            print(f"\n  file1.txt: {content!r}")

            # read строки с декодированием:
            readme = zf.read("README.txt").decode("utf-8")
            print(f"  README.txt: {readme!r}")

            # Открыть как файл (для больших файлов):
            # with zf.open("file1.txt") as f:
            #     data = f.read()

        # -------------------------------------------------------------
        # РАСПАКОВКА
        # -------------------------------------------------------------
        # extract(member, path) — распаковать один файл.
        # extractall(path) — распаковать всё.
        # ВАЖНО: extractall уязвим к zip-slip (path traversal) —
        # проверяйте имена файлов в недоверенных архивах!
        extract_dir = Path(tmp) / "extracted"
        extract_dir.mkdir()

        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        print(f"\n  распаковано в {extract_dir.name}:")
        for p in sorted(extract_dir.rglob("*")):
            if p.is_file():
                print(f"    {p.relative_to(extract_dir)} "
                      f"({p.stat().st_size} байт)")

        # -------------------------------------------------------------
        # ПРОВЕРКА ЦЕЛОСТНОСТИ
        # -------------------------------------------------------------
        # testzip() — проверить CRC всех файлов.
        # Возвращает имя первого повреждённого или None.
        with zipfile.ZipFile(zip_path, "r") as zf:
            bad = zf.testzip()
            print(f"\n  testzip(): {'всё ок' if bad is None else f'повреждён: {bad}'}")

        # -------------------------------------------------------------
        # ЧТЕНИЕ В ПАМЯТЬ (без распаковки на диск)
        # -------------------------------------------------------------
        # io.BytesIO с zipfile — читаем из байтового буфера.
        import io
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as zf:
            zf.writestr("test.txt", "content in memory")
        # Теперь можно читать «на лету»:
        with zipfile.ZipFile(buffer, "r") as zf:
            print(f"\n  in-memory: {zf.read('test.txt')!r}")


# =====================================================================
# РАЗДЕЛ 13. TARFILE — АРХИВЫ .TAR / .TAR.GZ
# =====================================================================

def demo_tarfile() -> None:
    """
    tarfile — работа с .tar архивами (POSIX).

    ОСОБЕННОСТИ:
      - Стандарт Unix (tar = tape archive).
      - Сохраняет права, владельца, симлинки.
      - Обычно комбинируется с gzip/bz2/xz:
        .tar.gz (tgz), .tar.bz2 (tbz2), .tar.xz (txz).
      - НЕ сжимает сам по себе (только контейнер).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Unix-ориентированные проекты.
      - Сохранение метаданных (права, симлинки).
      - Дистрибутивы (исходники).
      - Бэкапы с сохранением структуры.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Кроссплатформенные архивы (лучше zip).
      - Windows-ориентированные проекты.
    """
    print("\n" + "=" * 60)
    print("13. TARFILE")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmp:
        # Создаём тестовые файлы.
        source_dir = Path(tmp) / "source"
        source_dir.mkdir()
        (source_dir / "file1.txt").write_text("hello", encoding="utf-8")
        (source_dir / "file2.txt").write_text("world", encoding="utf-8")
        (source_dir / "sub").mkdir()
        (source_dir / "sub" / "file3.txt").write_text("nested", encoding="utf-8")

        # -------------------------------------------------------------
        # СОЗДАНИЕ .TAR.GZ
        # -------------------------------------------------------------
        # tarfile.open(name, mode) — открыть/создать архив.
        # Режимы:
        #   'r'     — читать (без сжатия).
        #   'r:gz'  — читать .tar.gz.
        #   'r:bz2' — читать .tar.bz2.
        #   'r:xz'  — читать .tar.xz.
        #   'w'     — создать.
        #   'w:gz'  — создать .tar.gz.
        #   'w:bz2' — создать .tar.bz2.
        #   'w:xz'  — создать .tar.xz.
        #   'a'     — добавить.

        tar_gz_path = Path(tmp) / "archive.tar.gz"

        with tarfile.open(tar_gz_path, "w:gz") as tf:
            # add(path, arcname=...) — добавить файл/директорию.
            # Для директории — рекурсивно добавит всё содержимое.
            tf.add(source_dir, arcname="source")

            # Можно добавить «виртуальный» файл:
            import io
            data = b"virtual file content"
            info = tarfile.TarInfo(name="README.txt")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))

        print(f"  создан {tar_gz_path.name}: {tar_gz_path.stat().st_size} байт")

        # -------------------------------------------------------------
        # ЧТЕНИЕ АРХИВА
        # -------------------------------------------------------------
        with tarfile.open(tar_gz_path, "r:gz") as tf:
            # getnames() — список имён.
            print(f"\n  содержимое: {tf.getnames()}")

            # getmembers() — список TarInfo (метаданные).
            print("\n  метаданные:")
            for member in tf.getmembers():
                kind = "dir" if member.isdir() else "file" if member.isfile() else "?"
                print(f"    {member.name:30} "
                      f"size={member.size:4} "
                      f"mode={oct(member.mode)} "
                      f"mtime={int(member.mtime)} "
                      f"type={kind}")

            # extractfile(name) — открыть файл как file-like.
            f = tf.extractfile("source/file1.txt")
            if f is not None:
                print(f"\n  file1.txt: {f.read()!r}")

            # extractall(path) — распаковать всё.
            extract_dir = Path(tmp) / "extracted"
            extract_dir.mkdir()
            tf.extractall(extract_dir, filter="data")   # безопасный фильтр!
            print(f"\n  распаковано в {extract_dir.name}")

        # -------------------------------------------------------------
        # БЕЗОПАСНОСТЬ: filter= (Python 3.12+)
        # -------------------------------------------------------------
        # tarfile.extractall() по умолчанию уязвим к path traversal
        # (архив с ../../etc/passwd). В Python 3.12+ добавлен
        # параметр filter= для безопасной распаковки:
        #   'data'    — безопасно (рекомендуется).
        #   'tar'     — компромисс.
        #   'fully_trusted' — без проверок (для своих архивов).
        print("\n  ⚠️ filter='data' (3.12+) — защита от path traversal.")

        # -------------------------------------------------------------
        # СЖАТИЕ: ВСЕ ТРИ ВАРИАНТА
        # -------------------------------------------------------------
        for ext, mode in [(".tar", "w"), (".tar.gz", "w:gz"),
                          (".tar.bz2", "w:bz2"), (".tar.xz", "w:xz")]:
            path = Path(tmp) / f"test{ext}"
            with tarfile.open(path, mode) as tf:
                tf.add(source_dir, arcname="source")
            size = path.stat().st_size
            print(f"  {ext:10}: {size:5} байт")

        # -------------------------------------------------------------
        # TAR vs ZIP
        # -------------------------------------------------------------
        print("\n  Сравнение:")
        print("    tar:  POSIX-стандарт, сохраняет права/симлинки,")
        print("          НЕ сжимает сам (комбинируется с gz/bz2/xz).")
        print("    zip:  кроссплатформенный, сжимает сам,")
        print("          НЕ сохраняет Unix-права (только базовые).")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """Прогоняет все демонстрации подряд."""
    print("=" * 60)
    print("СЕРИАЛИЗАЦИЯ, ХЕШИ И АРХИВЫ — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    demo_pickle()
    demo_shelve()
    demo_struct()
    demo_hashlib()
    demo_hmac()
    demo_base64()
    demo_binascii()
    demo_zlib()
    demo_gzip()
    demo_bz2()
    demo_lzma()
    demo_zipfile()
    demo_tarfile()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
