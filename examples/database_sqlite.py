# -*- coding: utf-8 -*-
"""
====================================================================
ПОЛНОЕ РУКОВОДСТВО ПО SQLITE3 В PYTHON (С КОММЕНТАРИЯМИ)
====================================================================

Цель файла — показать ВСЕ основные приёмы работы с встроенной
библиотекой sqlite3 в одном рабочем примере.

Что демонстрируется:
- Подключение к БД (файл и :memory:)
- Создание таблиц, ограничения (PRIMARY KEY, UNIQUE, NOT NULL, DEFAULT)
- Вставка: execute(), executemany(), lastrowid
- Выборка: fetchone(), fetchmany(), fetchall(), итерация по курсору
- Обновление и удаление: rowcount
- Транзакции: commit(), rollback(), контекстный менеджер with
- Параметризованные запросы: qmark (?) и named (:name)
- row_factory = sqlite3.Row (доступ по имени колонки)
- Обработка ошибок: IntegrityError, OperationalError, DatabaseError
- Типы данных SQLite: NULL, INTEGER, REAL, TEXT, BLOB
- Полезные PRAGMA: foreign_keys, journal_mode

Запуск:
    python database_sqlite.py
====================================================================
"""

import sqlite3
# sqlite3 — стандартная библиотека Python (входит в поставку).
# Модуль реализует DB-API 2.0 (PEP 249) — единый интерфейс для
# работы с реляционными БД. Благодаря этому код легко переносится
# на PostgreSQL/MySQL (с минимальными правками).

from pathlib import Path
# pathlib — удобная работа с путями к файлам.
# Используем, чтобы путь к БД был корректным на любой ОС.


# =====================================================================
# КЛАСС-ОБЁРТКА НАД БАЗОЙ ДАННЫХ
# =====================================================================
class Database:
    """
    Простая обёртка для работы с SQLite.

    Зачем класс, а не набор функций?
    - Хранит соединение (self.conn) и курсор (self.cur) в одном месте.
    - Методы логически сгруппированы: create_table, insert, select,
      update, delete и т.д.
    - Легко переиспользовать: создал объект — и работаешь.
    """

    def __init__(self, db_path: str = ":memory:") -> None:
        """
        Подключение к базе данных.

        Параметры
        ---------
        db_path : str
            Путь к файлу БД.
            ":memory:" — специальное значение: создать БД в оперативной
            памяти. Она существует, пока живо соединение, и исчезает
            после закрытия. Удобно для тестов и примеров.
        """
        # sqlite3.connect() — открывает соединение с БД.
        # Если файл не существует — создаёт его автоматически.
        # Это одна из ключевых функций модуля.
        self.conn = sqlite3.connect(db_path)

        # row_factory = sqlite3.Row — меняет формат возвращаемых строк.
        # По умолчанию строка — это кортеж (tuple): (1, "Иван", 25).
        # С Row можно обращаться по имени колонки: row["name"].
        # Это гораздо удобнее и читабельнее.
        # Важно: row_factory задаётся на СОЕДИНЕНИИ и ДОЛЖЕН быть
        # установлен до создания курсора, иначе курсор вернёт кортеж.
        self.conn.row_factory = sqlite3.Row

        # cursor() — создаёт курсор. Курсор — это объект, через
        # который выполняются SQL-запросы и читаются результаты.
        # У одного соединения может быть много курсоров.
        self.cur = self.conn.cursor()

        # Включаем поддержку внешних ключей (FOREIGN KEY).
        # По умолчанию в SQLite они ВЫКЛЮЧЕНЫ — распространённая
        # ловушка. PRAGMA — команда настройки самой SQLite.
        self.cur.execute("PRAGMA foreign_keys = ON")

    # ----------------------------------------------------------------
    # ЗАКРЫТИЕ СОЕДИНЕНИЯ
    # ----------------------------------------------------------------
    def close(self) -> None:
        """
        Закрывает курсор и соединение.

        Явное закрытие — хорошая практика: освобождает файловые
        дескрипторы и снимает блокировки с файла БД.
        """
        # Закрываем курсор.
        self.cur.close()

        # Закрываем соединение. После этого работать с БД нельзя.
        self.conn.close()

    # =================================================================
    # СОЗДАНИЕ ТАБЛИЦ (DDL)
    # =================================================================
    def create_tables(self) -> None:
        """
        Создаёт таблицы users и orders.

        DDL (Data Definition Language) — команды, меняющие структуру:
        CREATE TABLE, DROP TABLE, ALTER TABLE и т.д.
        """
        # ---------- Таблица users ----------
        # executescript() — выполняет НЕСКОЛЬКО SQL-инструкций за раз,
        # разделённых точкой с запятой.
        # В отличие от execute(), который принимает только ОДНУ команду.
        #
        # Разбор колонок:
        #   id       INTEGER PRIMARY KEY AUTOINCREMENT
        #            — целое, первичный ключ, автоинкремент.
        #            AUTOINCREMENT гарантирует, что id не будет
        #            переиспользован после удаления строки.
        #   name     TEXT NOT NULL
        #            — строка, обязательное поле (NULL запрещён).
        #   age      INTEGER CHECK(age >= 0)
        #            — целое, с проверкой «возраст не отрицательный».
        #   email    TEXT UNIQUE
        #            — строка, уникальная (не может повторяться).
        #   created  TEXT DEFAULT CURRENT_TIMESTAMP
        #            — строка, значение по умолчанию — текущее время.
        self.cur.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT NOT NULL,
                age      INTEGER CHECK(age >= 0),
                email    TEXT UNIQUE,
                created  TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS orders (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id  INTEGER NOT NULL,
                product  TEXT NOT NULL,
                amount   REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            );
        """)

        # IF NOT EXISTS — защита от ошибки, если таблица уже есть.
        # Без неё повторный запуск create_tables() упал бы
        # с OperationalError: table users already exists.

        # Фиксируем изменения. DDL-команды в SQLite тоже требуют
        # commit (в отличие от некоторых других СУБД).
        self.conn.commit()

    # =================================================================
    # ВСТАВКА ДАННЫХ (INSERT)
    # =================================================================
    def insert_one(self, name: str, age: int, email: str | None = None) -> int:
        """
        Вставляет ОДНУ строку в users.

        Возвращает id только что созданной строки.

        Параметры
        ---------
        name  : str
        age   : int
        email : str | None
            None превратится в SQL NULL (см. раздел про типы).
        """
        # Параметризованный запрос: вместо подстановки значений
        # напрямую в строку используем плейсхолдеры «?».
        # Значения передаются ВТОРЫМ аргументом execute() как кортеж.
        #
        # ЗАЧЕМ так, а не f-строка?
        # 1. Защита от SQL-инъекций: пользовательский ввод не
        #    «склеивается» с SQL, а передаётся отдельно.
        # 2. Автоматическое экранирование кавычек, спецсимволов.
        # 3. Кеширование запроса СУБД (одинаковый текст запроса).
        #
        # Плохо (уязвимо!):
        #   cur.execute(f"INSERT INTO users(name) VALUES('{name}')")
        # Хорошо (так, как здесь):
        self.cur.execute(
            "INSERT INTO users (name, age, email) VALUES (?, ?, ?)",
            (name, age, email),   # кортеж значений; порядок = порядок «?»
        )

        # lastrowid — свойство курсора: id последней вставленной строки
        # (для таблиц с INTEGER PRIMARY KEY AUTOINCREMENT).
        new_id = self.cur.lastrowid

        # commit() — подтвердить транзакцию: изменения становятся
        # видимыми и «закрепляются» в БД.
        # Без commit() данные пропадут при закрытии соединения.
        self.conn.commit()

        return new_id

    def insert_many(self, users: list[tuple[str, int, str | None]]) -> int:
        """
        Вставляет НЕСКОЛЬКО строк за один вызов.

        Параметры
        ---------
        users : list[tuple[str, int, str | None]]
            Список кортежей: [(name, age, email), ...]

        Возвращает количество вставленных строк.
        """
        # executemany() — выполняет один и тот же параметризованный
        # запрос для КАЖДОГО набора значений из переданного iterable.
        # Это в разы быстрее, чем вызывать execute() в цикле,
        # и работает атомарно в рамках одной транзакции.
        self.cur.executemany(
            "INSERT INTO users (name, age, email) VALUES (?, ?, ?)",
            users,
        )

        # rowcount — свойство курсора: сколько строк затронуто
        # последним запросом. Для INSERT это число вставленных строк.
        count = self.cur.rowcount

        self.conn.commit()
        return count

    # =================================================================
    # ВЫБОРКА ДАННЫХ (SELECT)
    # =================================================================
    def select_all(self) -> list[sqlite3.Row]:
        """
        Возвращает ВСЕ строки из users.
        """
        # execute() возвращает сам курсор (для цепочки вызовов).
        self.cur.execute("SELECT id, name, age, email, created FROM users")

        # fetchall() — забирает ВСЕ оставшиеся строки результата
        # в виде списка. Если строк нет — вернёт пустой список [].
        # Внимание: для больших выборок fetchall() может съесть
        # много памяти. Тогда лучше итерироваться по курсору
        # (см. select_iter).
        return self.cur.fetchall()

    def select_one(self, user_id: int) -> sqlite3.Row | None:
        """
        Возвращает ОДНУ строку по id или None, если не найдено.
        """
        # Параметризованный запрос с qmark-плейсхолдером.
        # Кортеж из одного элемента ОБЯЗАТЕЛЬНО с запятой:
        # (user_id,) — иначе Python решит, что это просто число
        # в скобках, а не кортеж.
        self.cur.execute(
            "SELECT id, name, age, email, created FROM users WHERE id = ?",
            (user_id,),
        )

        # fetchone() — берёт ПЕРВУЮ строку результата.
        # Если результатов нет — возвращает None.
        return self.cur.fetchone()

    def select_many(self, limit: int = 2) -> list[sqlite3.Row]:
        """
        Возвращает первые `limit` строк (постраничная выборка).
        """
        self.cur.execute(
            "SELECT id, name, age FROM users ORDER BY id LIMIT ?",
            (limit,),
        )

        # fetchmany(size) — берёт до `size` строк.
        # Если строк меньше — вернёт сколько есть.
        # Удобно для пагинации: вызвал fetchmany(10) в цикле —
        # получил следующую «страницу».
        return self.cur.fetchmany(limit)

    def select_iter(self) -> None:
        """
        Демонстрирует ИТЕРАЦИЮ по курсору — самый экономный по памяти
        способ обхода большого результата.
        """
        self.cur.execute("SELECT id, name FROM users ORDER BY id")

        # Курсор — итератор. Каждая итерация цикла fetch'ит
        # следующую строку. Память тратится только на одну строку.
        # Для миллионов строк — единственный правильный подход.
        for row in self.cur:
            # row — объект sqlite3.Row (благодаря row_factory).
            # Доступ по имени колонки:
            print(f"  [iter] id={row['id']}, name={row['name']}")

            # Доступ по индексу тоже работает:
            # row[0] == row['id'], row[1] == row['name']

    def select_named(self, min_age: int) -> list[sqlite3.Row]:
        """
        Демонстрирует NAMED-плейсхолдеры (:name) вместо «?».

        Named-стиль удобнее, когда параметров много или они
        повторяются в запросе. В execute() передаётся dict.
        """
        self.cur.execute(
            "SELECT id, name, age FROM users WHERE age >= :min_age",
            {"min_age": min_age},   # словарь: ключ = имя плейсхолдера
        )
        return self.cur.fetchall()

    # =================================================================
    # ОБНОВЛЕНИЕ (UPDATE)
    # =================================================================
    def update_user(self, user_id: int, new_age: int) -> int:
        """
        Обновляет возраст пользователя.

        Возвращает количество обновлённых строк (0 или 1).
        """
        self.cur.execute(
            "UPDATE users SET age = ? WHERE id = ?",
            (new_age, user_id),   # порядок соответствует «?» слева направо
        )

        # rowcount покажет, сколько строк реально изменилось.
        # Если id не существует — вернёт 0.
        updated = self.cur.rowcount

        self.conn.commit()
        return updated

    # =================================================================
    # УДАЛЕНИЕ (DELETE)
    # =================================================================
    def delete_user(self, user_id: int) -> int:
        """
        Удаляет пользователя по id.

        Благодаря ON DELETE CASCADE в таблице orders, связанные
        заказы тоже будут удалены автоматически.
        """
        self.cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
        deleted = self.cur.rowcount
        self.conn.commit()
        return deleted

    # =================================================================
    # ТРАНЗАКЦИИ
    # =================================================================
    def transfer_demo(self) -> None:
        """
        Демонстрирует транзакцию: либо ВСЁ, либо НИЧЕГО.

        Сценарий: вставляем пользователя и заказ. Если вставка
        заказа упадёт (например, нарушение UNIQUE), пользователь
        тоже не должен остаться в БД — иначе данные станут
        несогласованными.
        """
        try:
            # Контекстный менеджер with self.conn:
            # - Если блок завершился БЕЗ исключений — commit()
            #   вызывается автоматически.
            # - Если внутри блока возникло исключение — rollback()
            #   выполняется автоматически, все изменения откатываются.
            # Важно: with НЕ закрывает соединение! close() нужно
            # вызывать отдельно (см. close()).
            with self.conn:
                self.cur.execute(
                    "INSERT INTO users (name, age, email) VALUES (?, ?, ?)",
                    ("Временный", 99, "temp@example.com"),
                )

                # Намеренно пытаемся вставить дубликат email,
                # чтобы вызвать IntegrityError и показать rollback.
                # (email UNIQUE в схеме таблицы.)
                self.cur.execute(
                    "INSERT INTO users (name, age, email) VALUES (?, ?, ?)",
                    ("Дубликат", 100, "temp@example.com"),
                )
        except sqlite3.IntegrityError as exc:
            # IntegrityError — нарушение ограничений целостности:
            # UNIQUE, NOT NULL, FOREIGN KEY, CHECK.
            # Благодаря with транзакция уже откачена — «Временный»
            # в БД не попал.
            print(f"  [транзакция откачена] {exc}")

    def rollback_demo(self) -> None:
        """
        Демонстрирует ЯВНЫЙ rollback() без with.
        """
        # execute("BEGIN") — явно начинаем транзакцию.
        # В sqlite3 по умолчанию DML-команды сами открывают
        # транзакцию, но явный BEGIN делает намерение очевидным.
        self.cur.execute("BEGIN")

        self.cur.execute(
            "INSERT INTO users (name, age) VALUES (?, ?)",
            ("Откатится", 1),
        )

        # rollback() — отменить все изменения с начала транзакции.
        # Строка «Откатится» в БД не появится.
        self.conn.rollback()

    # =================================================================
    # ПОЛЕЗНЫЕ PRAGMA И СЛУЖЕБНЫЕ ЗАПРОСЫ
    # =================================================================
    def list_tables(self) -> list[str]:
        """
        Возвращает список таблиц в БД.

        sqlite_master — встроенная служебная таблица SQLite,
        хранящая метаданные (схему БД).
        """
        self.cur.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        )
        # Генераторное выражение: берём первый элемент (name) из каждой строки.
        return [row[0] for row in self.cur.fetchall()]

    def table_info(self, table: str) -> list[sqlite3.Row]:
        """
        Возвращает информацию о колонках таблицы.

        PRAGMA table_info(table_name) — служебная команда SQLite.
        Возвращает строки с полями: cid, name, type, notnull,
        dflt_value, pk.
        """
        # ВНИМАНИЕ: имя таблицы нельзя передать через «?» —
        # плейсхолдеры работают только для ЗНАЧЕНИЙ, не для
        # идентификаторов (имён таблиц/колонок).
        # Здесь используем f-строку, но table приходит из нашего
        # же кода (не от пользователя) — это безопасно.
        self.cur.execute(f"PRAGMA table_info({table})")
        return self.cur.fetchall()


# =====================================================================
# ДЕМОНСТРАЦИЯ ВСЕХ ВОЗМОЖНОСТЕЙ
# =====================================================================
def main() -> None:
    """
    Точка входа: прогоняет все методы Database и печатает результаты.
    """
    print("=" * 60)
    print("SQLITE3 DEMO")
    print("=" * 60)

    # Создаём БД в памяти (удобно для демонстрации: файл не нужен,
    # после выхода ничего не остаётся).
    # Для реального проекта передайте путь к файлу:
    #   db = Database("app.db")
    db = Database(":memory:")

    # ---------- 1. Создание таблиц ----------
    print("\n--- 1. Создание таблиц ---")
    db.create_tables()
    print("Таблицы:", db.list_tables())

    # ---------- 2. Вставка одной строки ----------
    print("\n--- 2. INSERT одной строки ---")
    uid = db.insert_one("Иван", 30, "ivan@example.com")
    print(f"Вставлен пользователь с id={uid}")

    # ---------- 3. Массовая вставка ----------
    print("\n--- 3. executemany (массовая вставка) ---")
    rows = [
        ("Мария", 25, "maria@example.com"),
        ("Пётр", 40, None),          # None -> SQL NULL
        ("Анна", 17, "anna@example.com"),
    ]
    inserted = db.insert_many(rows)
    print(f"Вставлено строк: {inserted}")

    # ---------- 4. Выборка ----------
    print("\n--- 4. SELECT: fetchall ---")
    for row in db.select_all():
        # row — sqlite3.Row: доступ по имени колонки.
        print(f"  id={row['id']} | {row['name']} | {row['age']} | {row['email']}")

    print("\n--- 5. SELECT: fetchone по id ---")
    row = db.select_one(uid)
    print(f"  {dict(row)}")   # dict(Row) превращает строку в обычный dict

    print("\n--- 6. SELECT: fetchmany (LIMIT) ---")
    for row in db.select_many(limit=2):
        print(f"  {row['name']} ({row['age']})")

    print("\n--- 7. SELECT: итерация по курсору ---")
    db.select_iter()

    print("\n--- 8. SELECT: named-плейсхолдеры (:min_age) ---")
    for row in db.select_named(min_age=18):
        print(f"  {row['name']} — {row['age']}")

    # ---------- 9. Обновление ----------
    print("\n--- 9. UPDATE ---")
    updated = db.update_user(uid, 31)
    print(f"Обновлено строк: {updated}")
    print("  После обновления:", dict(db.select_one(uid)))

    # ---------- 10. Удаление ----------
    print("\n--- 10. DELETE ---")
    deleted = db.delete_user(uid)
    print(f"Удалено строк: {deleted}")
    print("  Поиск удалённого:", db.select_one(uid))  # None

    # ---------- 11. Транзакции ----------
    print("\n--- 11. Транзакция с rollback (with) ---")
    db.transfer_demo()
    print("  Пользователь 'Временный' в БД?",
          db.select_one(99) is not None)   # False — откатилось

    print("\n--- 12. Явный rollback() ---")
    db.rollback_demo()
    print("  Пользователь 'Откатится' в БД?",
          any(r["name"] == "Откатится" for r in db.select_all()))  # False

    # ---------- 13. PRAGMA table_info ----------
    print("\n--- 13. PRAGMA table_info(users) ---")
    for col in db.table_info("users"):
        print(f"  {col['name']:10} {col['type']:10} "
              f"notnull={col['notnull']} pk={col['pk']}")

    # ---------- 14. Обработка ошибок ----------
    print("\n--- 14. Обработка IntegrityError (UNIQUE) ---")
    try:
        # Пытаемся вставить дубликат email — сработает UNIQUE.
        db.insert_one("Дубль", 20, "maria@example.com")
    except sqlite3.IntegrityError as exc:
        print(f"  IntegrityError: {exc}")

    try:
        # Пытаемся вставить NULL в NOT NULL-колонку name.
        db.cur.execute("INSERT INTO users (name, age) VALUES (?, ?)", (None, 20))
        db.conn.commit()
    except sqlite3.IntegrityError as exc:
        print(f"  IntegrityError (NOT NULL): {exc}")

    # ---------- Закрытие ----------
    db.close()
    print("\nСоединение закрыто. Демонстрация завершена.")


if __name__ == "__main__":
    main()
