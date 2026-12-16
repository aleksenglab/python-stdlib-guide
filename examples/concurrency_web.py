# -*- coding: utf-8 -*-
"""
====================================================================
МНОГОПОТОЧНОСТЬ, АСИНХРОННОСТЬ И ОТЛАДКА В PYTHON
====================================================================

Семь ключевых модулей стандартной библиотеки:

  1. threading      — потоки (общая память, GIL)
  2. multiprocessing — процессы (обход GIL, отдельная память)
  3. asyncio        — корутины, event loop, async/await
  4. subprocess     — запуск внешних программ
  5. logging        — логирование (уровни, handlers, форматы)
  6. unittest       — модульные тесты
  7. argparse       — разбор аргументов командной строки

Для каждой функции: ЧТО делает, ЗАЧЕМ нужна, КОГДА применять.

Запуск:
    python concurrency_debug_demo.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------

import threading
# threading — потоки внутри одного процесса. Общая память,
# но GIL не даёт выполнять Python-байткод параллельно.

import multiprocessing
# multiprocessing — отдельные процессы. Обходят GIL, но
# обмен данными дороже (нужна сериализация/pickle).

import asyncio
# asyncio — асинхронность на корутинах. Один поток,
# но тысячи одновременных задач через event loop.

import subprocess
# subprocess — запуск внешних программ. Правильная
# замена os.system() и os.popen().

import logging
# logging — логирование. Гибкая настройка уровней,
# обработчиков, форматов.

import unittest
# unittest — модульные тесты. Стандартный фреймворк.

import argparse
# argparse — разбор аргументов командной строки.

import time
# time — для sleep и замеров длительности.

import sys
# sys — для вывода в stderr и работы с интерпретатором.

import io
# io — StringIO для перехвата логов в демо.

import os
# os — для получения PID процесса.


# =====================================================================
# РАЗДЕЛ 1. THREADING — ПОТОКИ
# =====================================================================

def demo_threading_basic() -> None:
    """
    threading — потоки внутри одного процесса.

    ЗАЧЕМ:
      - Параллельное выполнение I/O-операций (сеть, файлы):
        пока один поток ждёт ответа, другие работают.
      - Отзывчивость GUI: тяжёлая работа в фоне.
      - Общая память: потоки видят одни и те же данные
        (но нужны блокировки от гонок).

    ВАЖНО ПРО GIL:
      GIL (Global Interpreter Lock) — глобальная блокировка
      интерпретатора. В каждый момент только ОДИН поток
      выполняет Python-байткод. Поэтому:
      - Потоки НЕ ускоряют CPU-bound задачи (чистые вычисления).
      - Потоки ХОРОШИ для I/O-bound задач (сеть, файлы, sleep).
      - Для CPU-bound нужен multiprocessing.
    """
    print("\n" + "=" * 60)
    print("1. THREADING — ПОТОКИ")
    print("=" * 60)

    # -------------------------------------------------------------
    # СОЗДАНИЕ И ЗАПУСК ПОТОКА
    # -------------------------------------------------------------
    # threading.Thread(target=func, args=(...), daemon=False)
    #   target — функция, которую выполнит поток.
    #   args   — кортеж позиционных аргументов.
    #   kwargs — словарь именованных аргументов.
    #   daemon — если True, поток умрёт при выходе из main.
    #   name   — имя потока (для отладки).

    def worker(name: str, delay: float) -> None:
        """Функция, выполняемая в потоке."""
        print(f"  [{name}] старт (thread id = {threading.get_ident()})")
        time.sleep(delay)   # имитируем I/O-ожидание
        print(f"  [{name}] конец")

    # Создаём потоки — они ещё не запущены.
    t1 = threading.Thread(target=worker, args=("A", 0.1), name="worker-A")
    t2 = threading.Thread(target=worker, args=("B", 0.1), name="worker-B")

    # start() — запустить поток. Неблокирующий вызов.
    t1.start()
    t2.start()

    # join(timeout=None) — ДОЖДАТЬСЯ завершения потока.
    # Без join() main может закончиться раньше потоков.
    t1.join()
    t2.join()
    print("  main: все потоки завершены")

    # -------------------------------------------------------------
    # RACE CONDITION И LOCK
    # -------------------------------------------------------------
    # Гонка (race condition): два потока одновременно меняют
    # общие данные без синхронизации — результат непредсказуем.
    # Классический пример: инкремент счётчика.

    print("\n  --- Race condition (без Lock) ---")
    counter = {"value": 0}

    def increment_unsafe(n: int) -> None:
        for _ in range(n):
            # Читаем — меняем — записываем.
            # Между этими шагами другой поток может вклиниться!
            counter["value"] += 1

    threads = [threading.Thread(target=increment_unsafe, args=(10000,))
               for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"  ожидалось 40000, получилось {counter['value']}")
    print("  (обычно меньше 40000 — потерянные обновления)")

    print("\n  --- С Lock (правильно) ---")
    counter2 = {"value": 0}
    # Lock() — примитив синхронизации.
    # Внутри with lock: только ОДИН поток выполняет код.
    lock = threading.Lock()

    def increment_safe(n: int) -> None:
        for _ in range(n):
            with lock:                    # захватить блокировку
                counter2["value"] += 1    # критическая секция
            # при выходе из with — автоматически release()

    threads = [threading.Thread(target=increment_safe, args=(10000,))
               for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"  получилось {counter2['value']} (всегда 40000)")

    # -------------------------------------------------------------
    # threading.Lock — важно знать
    # -------------------------------------------------------------
    # lock.acquire() / lock.release() — ручной вариант.
    # with lock: — автоматический (рекомендуется!).
    # RLock — реентерабельная (тот же поток может взять повторно).
    # Event — флаг для сигнала между потоками.
    # Semaphore — ограничение числа одновременных доступов.
    # Condition — ожидание условия.
    # Barrier — точка синхронизации N потоков.

    # -------------------------------------------------------------
    # QUEUE — потокобезопасная очередь
    # -------------------------------------------------------------
    # queue.Queue (или threading — внутри threading есть своя
    # реализация через queue модуль). Потокобезопасна из коробки:
    # не нужны Lock для put/get.

    print("\n  --- Thread-safe Queue ---")
    import queue
    q: queue.Queue = queue.Queue()

    def producer() -> None:
        for i in range(5):
            q.put(i)                    # положить в очередь
            time.sleep(0.01)

    def consumer() -> None:
        results = []
        for _ in range(5):
            # get() блокирует, пока не появится элемент.
            # timeout — сколько ждать (иначе Queue.Empty).
            item = q.get(timeout=1.0)
            results.append(item)
            q.task_done()               # отметить обработку
        print(f"  consumer получил: {results}")

    tp = threading.Thread(target=producer)
    tc = threading.Thread(target=consumer)
    tp.start(); tc.start()
    tp.join(); tc.join()

    # -------------------------------------------------------------
    # ThreadPoolExecutor — высокоуровневый API
    # -------------------------------------------------------------
    # concurrent.futures.ThreadPoolExecutor — удобнее, чем
    # ручное управление потоками. Пул потоков + Future.
    from concurrent.futures import ThreadPoolExecutor, as_completed

    print("\n  --- ThreadPoolExecutor ---")

    def task(x: int) -> int:
        time.sleep(0.05)
        return x * x

    with ThreadPoolExecutor(max_workers=4) as executor:
        # map(func, iterable) — применить func к каждому элементу.
        # Возвращает итератор результатов В ПОРЯДКЕ ВХОДА.
        results = list(executor.map(task, [1, 2, 3, 4, 5]))
        print(f"  map: {results}")

        # submit + as_completed — результаты ПО МЕРЕ ГОТОВНОСТИ.
        futures = [executor.submit(task, x) for x in range(1, 6)]
        for future in as_completed(futures):
            print(f"  готово: {future.result()}")


# =====================================================================
# РАЗДЕЛ 2. MULTIPROCESSING — ПРОЦЕССЫ
# =====================================================================

# ВАЖНО: функции для multiprocessing должны быть на уровне модуля
# (не замыкания!), чтобы их можно было «сериализовать» (pickle)
# и передать в дочерний процесс. На Windows/macOS это обязательно.

def _mp_square(x: int) -> int:
    """Рабочая функция для multiprocessing.Pool."""
    return x * x


def _mp_worker(name: str, queue) -> None:
    """Рабочая функция для Process с обменом через Queue."""
    pid = os.getpid()
    queue.put(f"{name}: PID={pid}")
    time.sleep(0.05)
    queue.put(f"{name}: готово")


def _mp_increment(counter, lock, n: int) -> None:
    """
    Инкремент разделяемого счётчика из процесса.

    counter — multiprocessing.Value (обёртка над C-переменной).
    lock    — multiprocessing.Lock.
    """
    for _ in range(n):
        with lock:
            counter.value += 1


def demo_multiprocessing() -> None:
    """
    multiprocessing — отдельные процессы.

    ЗАЧЕМ:
      - Обход GIL: каждый процесс имеет свой интерпретатор
        и свой GIL. CPU-bound задачи реально ускоряются.
      - Изоляция: падение одного процесса не убивает остальные.
      - Использование всех ядер CPU.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Тяжёлые вычисления (обработка изображений, ML, парсинг).
      - Параллельная обработка больших наборов данных.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Мелкие задачи: overhead на создание процесса высок.
      - I/O-bound: потоки или asyncio эффективнее.

    ОТЛИЧИЕ ОТ ПОТОКОВ:
      - Память НЕ общая! Каждый процесс — своя копия.
      - Обмен данными — через pickle (медленнее).
      - Запуск процесса дороже (~50 мс vs ~1 мс у потока).
    """
    print("\n" + "=" * 60)
    print("2. MULTIPROCESSING — ПРОЦЕССЫ")
    print("=" * 60)

    # -------------------------------------------------------------
    # PROCESS — базовый запуск
    # -------------------------------------------------------------
    # multiprocessing.Process(target=func, args=(...)) —
    # то же API, что у Thread, но это отдельный процесс.
    # У Process есть .pid — идентификатор процесса.

    q = multiprocessing.Queue()
    p = multiprocessing.Process(target=_mp_worker, args=("worker", q))
    p.start()
    p.join()

    # Забираем сообщения из очереди.
    while not q.empty():
        print(f"  {q.get()}")

    # -------------------------------------------------------------
    # POOL — пул процессов
    # -------------------------------------------------------------
    # multiprocessing.Pool(processes=N) — пул из N процессов.
    # Удобно для «размазывания» задач по ядрам.

    print("\n  --- Pool ---")
    with multiprocessing.Pool(processes=2) as pool:
        # map(func, iterable) — применить func к каждому элементу
        # параллельно. Возвращает список результатов (в порядке входа).
        results = pool.map(_mp_square, [1, 2, 3, 4, 5])
        print(f"  map: {results}")

        # starmap — как map, но распаковывает кортежи аргументов.
        # apply / apply_async — для одиночных вызовов.

    # -------------------------------------------------------------
    # SHARED STATE: Value / Array
    # -------------------------------------------------------------
    # По умолчанию процессы НЕ разделяют память. Если нужно
    # общее состояние — используйте multiprocessing.Value/Array
    # (обёртки над C-переменными).
    #
    # ВАЖНО: они работают только для простых типов (int, float).
    # Для сложных структур — Manager().dict() / list() (медленнее).

    print("\n  --- Shared Value + Lock ---")
    counter = multiprocessing.Value("i", 0)   # 'i' = C int
    lock = multiprocessing.Lock()

    procs = [
        multiprocessing.Process(
            target=_mp_increment,
            args=(counter, lock, 5000),
        )
        for _ in range(2)
    ]
    for pr in procs:
        pr.start()
    for pr in procs:
        pr.join()
    print(f"  shared counter = {counter.value} (ожидалось 10000)")

    # -------------------------------------------------------------
    # ВАЖНО ДЛЯ WINDOWS / macOS
    # -------------------------------------------------------------
    # На Windows и macOS (spawn-режим) код при запуске процесса
    # импортирует модуль заново. Поэтому:
    #   1. Весь «запускающий» код — под if __name__ == "__main__".
    #   2. Функции-цели — на уровне модуля (не замыкания!).
    # На Linux (fork) — работает и без этого, но лучше
    # следовать правилам всегда.


# =====================================================================
# РАЗДЕЛ 3. ASYNCIO — АСИНХРОННОСТЬ
# =====================================================================

async def _async_fetch(name: str, delay: float) -> str:
    """
    Корутина-имитация сетевого запроса.

    async def — объявляет корутину (функцию, которую можно
    выполнять в event loop через await).

    await — приостановить корутину, пока «ждёт» другая.
    В это время event loop выполняет другие корутины.
    """
    print(f"  [{name}] старт")
    # asyncio.sleep — асинхронная пауза.
    # НЕ блокирует event loop (в отличие от time.sleep!).
    await asyncio.sleep(delay)
    print(f"  [{name}] конец")
    return f"{name}: ok"


def demo_asyncio() -> None:
    """
    asyncio — асинхронность на корутинах.

    ЗАЧЕМ:
      - Тысячи одновременных I/O-операций в ОДНОМ потоке.
      - Огромная экономия памяти и переключений контекста
        по сравнению с потоками.
      - Единый поток → нет гонок данных (если не мешать
        с blocking кодом).

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Высоконагруженные сетевые сервисы (веб-серверы, чаты).
      - Много одновременных запросов к API/БД.
      - WebSocket-соединения.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - CPU-bound задачи — asyncio не ускоряет вычисления
        (один поток, GIL). Для вычислений — multiprocessing.
      - Простые скрипты — сложность не оправдана.

    ВАЖНО:
      Внутри async-функции нельзя вызывать блокирующий код
      (time.sleep, requests.get, open().read() больших файлов) —
      это заморозит ВЕСЬ event loop.
      Для блокирующих операций используйте run_in_executor().
    """
    print("\n" + "=" * 60)
    print("3. ASYNCIO — АСИНХРОННОСТЬ")
    print("=" * 60)

    # -------------------------------------------------------------
    # БАЗОВЫЙ ПРИМЕР: одна корутина
    # -------------------------------------------------------------
    # asyncio.run(coro) — создать event loop, выполнить корутину,
    # закрыть loop. Точка входа для async-кода.
    async def one() -> None:
        result = await _async_fetch("one", 0.1)
        print(f"  результат: {result}")

    print("\n  --- asyncio.run: одна корутина ---")
    asyncio.run(one())

    # -------------------------------------------------------------
    # ПАРАЛЛЕЛЬНОЕ ВЫПОЛНЕНИЕ: gather
    # -------------------------------------------------------------
    # Если просто писать `await coro()` подряд — они выполняются
    # ПОСЛЕДОВАТЕЛЬНО. Чтобы параллельно — asyncio.gather().
    #
    # gather(*coros) — запускает корутины «одновременно» и
    # возвращает список результатов (в порядке аргументов).
    # Все корутины «ждут» sleep одновременно — общее время = max,
    # а не сумма.

    async def parallel() -> None:
        print("\n  --- asyncio.gather: параллельно ---")
        t0 = time.perf_counter()
        results = await asyncio.gather(
            _async_fetch("A", 0.2),
            _async_fetch("B", 0.2),
            _async_fetch("C", 0.2),
        )
        elapsed = time.perf_counter() - t0
        print(f"  результаты: {results}")
        print(f"  общее время: {elapsed:.2f} сек (а не 0.6!)")

    asyncio.run(parallel())

    # -------------------------------------------------------------
    # create_task — планирование задач
    # -------------------------------------------------------------
    # asyncio.create_task(coro) — обернуть корутину в Task и
    # сразу поставить в очередь event loop.
    # Используется, когда нужно запустить «фоновую» задачу.
    #
    # В отличие от gather, create_task возвращает сразу Task,
    # а ты продолжаешь работу. Позже можно await task.

    async def with_tasks() -> None:
        print("\n  --- create_task ---")
        # Создаём задачи — они начнут выполняться при первом await.
        t1 = asyncio.create_task(_async_fetch("T1", 0.1))
        t2 = asyncio.create_task(_async_fetch("T2", 0.15))

        # Продолжаем работу, пока задачи выполняются в фоне.
        print("  main: задачи запущены, делаю свою работу...")
        await asyncio.sleep(0.05)

        # Дожидаемся результатов.
        r1 = await t1
        r2 = await t2
        print(f"  результаты: {r1}, {r2}")

    asyncio.run(with_tasks())

    # -------------------------------------------------------------
    # СЕМАФОР — ограничение параллельности
    # -------------------------------------------------------------
    # asyncio.Semaphore(N) — не более N корутин одновременно.
    # Классика: не «задушить» сервер сотней одновременных
    # запросов; ограничить параллельность до 10.

    async def with_semaphore() -> None:
        print("\n  --- Semaphore (макс 2 одновременно) ---")
        sem = asyncio.Semaphore(2)

        async def limited(name: str) -> None:
            async with sem:            # захватить семафор
                print(f"  [{name}] получил разрешение")
                await asyncio.sleep(0.1)
                print(f"  [{name}] отпускаю")

        # Запускаем 5 задач — но не более 2 одновременно.
        await asyncio.gather(*[limited(f"task-{i}") for i in range(5)])

    asyncio.run(with_semaphore())

    # -------------------------------------------------------------
    # asyncio.Queue — очередь между корутинами
    # -------------------------------------------------------------
    # Аналогична queue.Queue, но для asyncio.
    # put() / get() — асинхронные, ждут, если очередь пуста/полна.

    async def with_queue() -> None:
        print("\n  --- asyncio.Queue ---")
        q: asyncio.Queue = asyncio.Queue()

        async def producer() -> None:
            for i in range(5):
                await q.put(i)
                await asyncio.sleep(0.01)
            await q.put(None)   # «стоп-сигнал»

        async def consumer() -> None:
            while True:
                item = await q.get()
                if item is None:
                    break
                print(f"  consumer: {item}")

        await asyncio.gather(producer(), consumer())

    asyncio.run(with_queue())

    # -------------------------------------------------------------
    # БЛОКИРУЮЩИЙ КОД В ASYNCIO: run_in_executor
    # -------------------------------------------------------------
    # Если внутри async нужно вызвать блокирующую функцию
    # (например, старую библиотеку), используйте
    # loop.run_in_executor(executor, func, *args) —
    # она выполнится в отдельном потоке/процессе.
    #
    # Пример:
    #   loop = asyncio.get_running_loop()
    #   result = await loop.run_in_executor(None, blocking_func, arg)

    async def with_executor() -> None:
        print("\n  --- run_in_executor ---")
        loop = asyncio.get_running_loop()

        def blocking() -> str:
            time.sleep(0.1)   # блокирующая операция
            return "blocking result"

        # Выполняем блокирующую функцию в пуле потоков,
        # НЕ блокируя event loop.
        result = await loop.run_in_executor(None, blocking)
        print(f"  результат: {result}")

    asyncio.run(with_executor())


# =====================================================================
# РАЗДЕЛ 4. SUBPROCESS — ЗАПУСК ВНЕШНИХ ПРОГРАММ
# =====================================================================

def demo_subprocess() -> None:
    """
    subprocess — запуск внешних программ.

    ЗАЧЕМ:
      - Запустить другую программу (git, ffmpeg, ls, python).
      - Получить её stdout/stderr.
      - Управлять кодами возврата и ошибками.
      - Передавать данные через stdin.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Интеграция с CLI-утилитами.
      - Запуск дочернего Python-скрипта.
      - Автоматизация (git pull, npm build, pytest).

    ВАЖНО:
      - НЕ используйте os.system() — он небезопасен
        (shell-инъекции) и не даёт контроля над потоками.
      - shell=True — опасен, если в args пользовательский ввод.
        Передавайте список аргументов без shell=True.
    """
    print("\n" + "=" * 60)
    print("4. SUBPROCESS — ВНЕШНИЕ ПРОЦЕССЫ")
    print("=" * 60)

    # -------------------------------------------------------------
    # subprocess.run — основной инструмент
    # -------------------------------------------------------------
    # run(args, ...) — запустить и ДОЖДАТЬСЯ завершения.
    # Возвращает CompletedProcess с полями:
    #   returncode — код возврата (0 = успех).
    #   stdout     — stdout (если capture_output=True).
    #   stderr     — stderr (если capture_output=True).
    #
    # Параметры:
    #   args             — список ["git", "status"] или строка с shell=True.
    #                      СПИСОК БЕЗОПАСНЕЕ — нет shell-инъекций!
    #   capture_output   — захватить stdout и stderr.
    #   text=True        — вернуть строки, а не bytes.
    #   check=True       — бросить CalledProcessError при коде != 0.
    #   timeout          — ограничить время (сек).
    #   cwd              — рабочая директория.
    #   env              — переменные окружения (по умолчанию os.environ).
    #   input            — данные для stdin (bytes или str при text=True).

    # Простой вызов: печатаем через тот же Python (работает на любой ОС).
    # (В Windows нет исполняемого файла `echo` — он встроен в cmd.)
    result = subprocess.run(
        [sys.executable, "-c", "print('hello from subprocess')"],
        capture_output=True,
        text=True,
        check=True,
    )
    print(f"\n  echo stdout: {result.stdout.strip()!r}")
    print(f"  echo returncode: {result.returncode}")

    # Получение версии Python через дочерний процесс.
    result = subprocess.run(
        [sys.executable, "--version"],
        capture_output=True,
        text=True,
    )
    print(f"\n  python --version: {result.stdout.strip()}")

    # -------------------------------------------------------------
    # ПЕРЕДАЧА ДАННЫХ ЧЕРЕЗ STDIN
    # -------------------------------------------------------------
    # input= — данные для stdin. Работает с text=True.
    result = subprocess.run(
        [sys.executable, "-c", "import sys; print(sys.stdin.read().upper())"],
        input="hello world",
        capture_output=True,
        text=True,
        check=True,
    )
    print(f"\n  stdin -> stdout: {result.stdout.strip()!r}")

    # -------------------------------------------------------------
    # ОБРАБОТКА ОШИБОК
    # -------------------------------------------------------------
    # check=True → CalledProcessError при ненулевом коде возврата.
    # У исключения есть .returncode, .stdout, .stderr.
    print("\n  --- обработка ошибок ---")
    try:
        # 'false' на Unix всегда возвращает 1.
        # На Windows такой команды нет, поэтому используем python -c.
        subprocess.run(
            [sys.executable, "-c", "import sys; sys.exit(1)"],
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        print(f"  CalledProcessError: код {exc.returncode}")

    # Timeout — если процесс работает слишком долго.
    try:
        subprocess.run(
            [sys.executable, "-c", "import time; time.sleep(10)"],
            timeout=0.5,
            check=True,
        )
    except subprocess.TimeoutExpired:
        print("  TimeoutExpired: процесс не уложился в 0.5 сек")

    # FileNotFoundError — если программы нет в PATH.
    try:
        subprocess.run(["nonexistent_command_xyz"])
    except FileNotFoundError:
        print("  FileNotFoundError: команда не найдена")

    # -------------------------------------------------------------
    # subprocess.Popen — асинхронный запуск
    # -------------------------------------------------------------
    # Popen — низкоуровневый класс. Нужен, когда:
    #   - процесс должен работать параллельно (не ждать сразу).
    #   - нужно общаться через stdin/stdout построчно.
    #   - нужен контроль над жизненным циклом (terminate, wait).
    #
    # run() внутри использует Popen — для 90% задач хватает run().

    print("\n  --- Popen ---")
    proc = subprocess.Popen(
        [sys.executable, "-c", "print('async line 1'); print('async line 2')"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    # communicate() — дождаться, получить stdout и stderr.
    # ВАЖНО: используйте communicate(), а не .read() — избежите deadlock.
    stdout, stderr = proc.communicate(timeout=5)
    print(f"  Popen stdout: {stdout.strip()}")
    print(f"  Popen returncode: {proc.returncode}")

    # -------------------------------------------------------------
    # PIPELINE (несколько процессов)
    # -------------------------------------------------------------
    # Классический shell-приём «a | b» можно воспроизвести:
    # stdout первого → stdin второго.
    #
    #   p1 = Popen(["ls"], stdout=PIPE)
    #   p2 = Popen(["grep", ".py"], stdin=p1.stdout, stdout=PIPE)
    #   p1.stdout.close()   # нужно, чтобы p1 получил SIGPIPE
    #   output = p2.communicate()[0]
    #
    # Здесь не показываем — зависит от ОС.

    # -------------------------------------------------------------
    # БЕЗОПАСНОСТЬ: shell=True
    # -------------------------------------------------------------
    # shell=True передаёт команду в системный shell (sh/cmd).
    # Это ОПАСНО, если в args пользовательский ввод:
    #   subprocess.run(f"echo {user_input}", shell=True)
    #   → user_input = "hi; rm -rf /" выполнит rm -rf /!
    #
    # Без shell=True список аргументов передаётся напрямую —
    # никаких инъекций.
    print("\n  ВАЖНО: используйте list-args без shell=True.")
    print("  shell=True — только осознанно и с экранированием.")


# =====================================================================
# РАЗДЕЛ 5. LOGGING — ЛОГИРОВАНИЕ
# =====================================================================

def demo_logging() -> None:
    """
    logging — логирование.

    ЗАЧЕМ:
      - print() не масштабируется: нельзя выключить, отфильтровать,
        направить в файл, добавить время/уровень.
      - logging решает всё это: уровни, обработчики, форматирование.

    УРОВНИ (по возрастанию важности):
      DEBUG    — подробная отладка (обычно выключен).
      INFO     — обычные события (запуск, подключение).
      WARNING  — что-то не так, но работа продолжается.
      ERROR    — ошибка, операция не выполнена.
      CRITICAL — критическая ошибка, приложение может упасть.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Почти всегда: логи в файл, мониторинг, отладка production.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Для вывода данных пользователю (это stdout/print).
      - Логи — для разработчиков/операторов, не для интерфейса.
    """
    print("\n" + "=" * 60)
    print("5. LOGGING — ЛОГИРОВАНИЕ")
    print("=" * 60)

    # -------------------------------------------------------------
    # БАЗОВАЯ НАСТРОЙКА: basicConfig
    # -------------------------------------------------------------
    # logging.basicConfig(level=, format=) — быстрая настройка
    # корневого логгера. Подходит для простых скриптов.
    #
    # ВАЖНО: basicConfig() работает только ОДИН раз (при первом
    # вызове). Повторные вызовы игнорируются.
    # force=True (Python 3.8+) — сбросить существующую конфигурацию.

    # Мы перенаправим лог в StringIO, чтобы продемонстрировать
    # настройку без засорения stdout.
    log_stream = io.StringIO()

    # Создаём свой логгер (рекомендуется для библиотек и приложений).
    # НЕ используйте корневой логгер напрямую — давайте имена.
    logger = logging.getLogger("demo")
    logger.setLevel(logging.DEBUG)
    # Не распространять в корневой логгер (иначе будут дубли).
    logger.propagate = False

    # Формат лога. Классические поля:
    #   %(asctime)s  — время (2026-12-15 14:30:45,123).
    #   %(name)s     — имя логгера.
    #   %(levelname)s — уровень (INFO, ERROR).
    #   %(message)s  — само сообщение.
    #   %(filename)s, %(lineno)d — файл и строка.
    #   %(funcName)s — имя функции.
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    # StreamHandler — выводит в поток (stdout/stderr/файл).
    # FileHandler — пишет в файл.
    # RotatingFileHandler — ротация по размеру.
    # TimedRotatingFileHandler — ротация по времени.
    # NullHandler — «ничего не делать» (для библиотек).
    handler = logging.StreamHandler(log_stream)
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    # -------------------------------------------------------------
    # ЗАПИСЬ СООБЩЕНИЙ
    # -------------------------------------------------------------
    # logger.debug/info/warning/error/critical(msg) —
    # записать сообщение с нужным уровнем.
    # Сообщения ниже level логгера игнорируются.
    logger.debug("подробная отладка")
    logger.info("запуск приложения")
    logger.warning("что-то подозрительное")
    logger.error("ошибка операции")
    logger.critical("критическая ошибка")

    print("  Захваченный лог:")
    for line in log_stream.getvalue().splitlines():
        print(f"    {line}")

    # -------------------------------------------------------------
    # ЛОГИРОВАНИЕ ИСКЛЮЧЕНИЙ
    # -------------------------------------------------------------
    # logger.exception(msg) — записать сообщение + traceback.
    # Вызывается ВНУТРИ except — автоматически берёт текущее
    # исключение.
    log_stream2 = io.StringIO()
    logger2 = logging.getLogger("demo2")
    logger2.setLevel(logging.DEBUG)
    logger2.propagate = False
    h2 = logging.StreamHandler(log_stream2)
    h2.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
    logger2.addHandler(h2)

    try:
        1 / 0
    except ZeroDivisionError:
        logger2.exception("деление на ноль")

    print("\n  exception() с traceback:")
    for line in log_stream2.getvalue().splitlines()[:4]:
        print(f"    {line}")
    print("    ... (далее traceback)")

    # -------------------------------------------------------------
    # ФОРМАТИРОВАНИЕ: %s, %d (ленивый logging)
    # -------------------------------------------------------------
    # Классический приём: logger.info("x = %s", x) — подстановка
    # откладывается до момента записи. Если уровень ниже INFO —
    # строка даже не форматируется (экономия CPU).
    #
    # Плохо: logger.debug(f"x = {x}") — f-строка вычисляется всегда.
    # Хорошо: logger.debug("x = %s", x) — вычисляется только если нужно.
    log_stream3 = io.StringIO()
    logger3 = logging.getLogger("demo3")
    logger3.setLevel(logging.WARNING)   # INFO отфильтруется
    logger3.propagate = False
    logger3.addHandler(logging.StreamHandler(log_stream3))

    logger3.info("это отфильтруется, строка %s не сформатируется", "дорогая")
    print("\n  INFO-сообщение не попало в лог (уровень WARNING):")
    print(f"    содержимое: {log_stream3.getvalue()!r}")


# =====================================================================
# РАЗДЕЛ 6. UNITTEST — МОДУЛЬНЫЕ ТЕСТЫ
# =====================================================================

# Тестируемые функции — вынесены на уровень модуля,
# чтобы unittest мог их импортировать.

def add(a: int, b: int) -> int:
    """Простая функция для тестирования."""
    return a + b


def divide(a: int, b: int) -> float:
    """Деление с проверкой деления на ноль."""
    if b == 0:
        raise ZeroDivisionError("деление на ноль")
    return a / b


class Calculator:
    """Простой класс для демонстрации тестирования состояния."""

    def __init__(self) -> None:
        self.value = 0

    def add(self, n: int) -> None:
        self.value += n

    def reset(self) -> None:
        self.value = 0


# -------------------------------------------------------------
# ТЕСТОВЫЕ КЛАССЫ
# -------------------------------------------------------------
# Класс тестов наследуется от unittest.TestCase.
# Методы с именем test_* — это тесты; unittest найдёт их сам.

class TestAddFunction(unittest.TestCase):
    """Тесты для функции add."""

    def test_positive(self) -> None:
        """2 + 3 = 5."""
        # assertEqual(a, b) — проверка равенства.
        self.assertEqual(add(2, 3), 5)

    def test_negative(self) -> None:
        """Отрицательные числа."""
        self.assertEqual(add(-1, -2), -3)

    def test_zero(self) -> None:
        self.assertEqual(add(0, 0), 0)

    def test_commutative(self) -> None:
        """a + b = b + a."""
        self.assertEqual(add(2, 3), add(3, 2))


class TestDivideFunction(unittest.TestCase):
    """Тесты для divide с проверкой исключений."""

    def test_normal(self) -> None:
        self.assertEqual(divide(10, 2), 5)

    def test_float_result(self) -> None:
        # assertAlmostEqual — для float с точностью.
        self.assertAlmostEqual(divide(1, 3), 0.333, places=3)

    def test_division_by_zero(self) -> None:
        """Деление на ноль должно бросать ZeroDivisionError."""
        # assertRaises — проверка, что исключение возникает.
        with self.assertRaises(ZeroDivisionError):
            divide(10, 0)

    def test_division_by_zero_with_message(self) -> None:
        """Проверка сообщения исключения."""
        with self.assertRaisesRegex(ZeroDivisionError, "деление"):
            divide(10, 0)


class TestCalculator(unittest.TestCase):
    """Тесты с setUp/tearDown."""

    # setUpClass — вызывается ОДИН РАЗ перед всеми тестами класса.
    # Полезно для дорогой инициализации (БД, файлы).
    @classmethod
    def setUpClass(cls) -> None:
        print("\n  [TestCalculator] setUpClass: подготовка класса")

    # tearDownClass — вызывается ОДИН РАЗ после всех тестов класса.
    @classmethod
    def tearDownClass(cls) -> None:
        print("  [TestCalculator] tearDownClass: очистка класса")

    # setUp — вызывается ПЕРЕД КАЖДЫМ тестом.
    # Идеально для создания чистого состояния.
    def setUp(self) -> None:
        self.calc = Calculator()

    # tearDown — вызывается ПОСЛЕ КАЖДОГО теста.
    # Идеально для освобождения ресурсов.
    def tearDown(self) -> None:
        pass

    def test_initial_value(self) -> None:
        self.assertEqual(self.calc.value, 0)

    def test_add(self) -> None:
        self.calc.add(5)
        self.assertEqual(self.calc.value, 5)

    def test_add_multiple(self) -> None:
        self.calc.add(3)
        self.calc.add(7)
        self.assertEqual(self.calc.value, 10)

    def test_reset(self) -> None:
        self.calc.add(10)
        self.calc.reset()
        self.assertEqual(self.calc.value, 0)

    # Пропуск теста: @unittest.skip(reason) — тест не запускается.
    @unittest.skip("демонстрация пропуска теста")
    def test_skipped(self) -> None:
        self.fail("никогда не выполнится")

    # Условный пропуск: @skipIf(condition, reason).
    @unittest.skipIf(sys.version_info < (3, 0), "нужен Python 3+")
    def test_python3(self) -> None:
        self.assertTrue(True)


def demo_unittest() -> None:
    """
    unittest — модульные тесты.

    ЗАЧЕМ:
      - Автоматическая проверка кода.
      - Ловля регрессий при рефакторинге.
      - Документация: тесты показывают, как код должен работать.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Почти в любом проекте.
      - Для библиотек — обязательно.
      - Для скриптов — хотя бы дымовые тесты.

    АЛЬТЕРНАТИВЫ:
      - pytest — более удобный и популярный (сторонний).
      - doctest — тесты в docstring.
      - nose2 — надстройка над unittest.
    """
    print("\n" + "=" * 60)
    print("6. UNITTEST — МОДУЛЬНЫЕ ТЕСТЫ")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОГРАММНЫЙ ЗАПУСК
    # -------------------------------------------------------------
    # В обычной жизни тесты запускают командой:
    #   python -m unittest test_module.py
    #   python -m unittest discover
    #
    # Программный запуск:
    # 1. Создать TestSuite и загрузить тесты.
    # 2. Запустить через TextTestRunner.
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestAddFunction))
    suite.addTests(loader.loadTestsFromTestCase(TestDivideFunction))
    suite.addTests(loader.loadTestsFromTestCase(TestCalculator))

    # verbosity=2 — подробный вывод (имя каждого теста).
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)


# =====================================================================
# РАЗДЕЛ 7. ARGPARSE — АРГУМЕНТЫ КОМАНДНОЙ СТРОКИ
# =====================================================================

def demo_argparse() -> None:
    """
    argparse — разбор аргументов командной строки.

    ЗАЧЕМ:
      - Пользователь передаёт параметры скрипту:
        python script.py input.txt --verbose --output result.txt
      - argparse разбирает их, проверяет типы, генерирует --help.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - CLI-скрипты и утилиты.
      - Скрипты с параметрами (входные/выходные файлы, флаги).

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Если параметров 1–2, достаточно sys.argv.
      - Для сложных CLI с подкомандами — клик/typer (сторонние).
    """
    print("\n" + "=" * 60)
    print("7. ARGPARSE — АРГУМЕНТЫ CLI")
    print("=" * 60)

    # -------------------------------------------------------------
    # СОЗДАНИЕ ПАРСЕРА
    # -------------------------------------------------------------
    # ArgumentParser(description=...) — описание для --help.
    # prog — имя программы (по умолчанию sys.argv[0]).
    parser = argparse.ArgumentParser(
        prog="concurrency_demo",
        description="Демонстрация argparse",
        epilog="Пример: %(prog)s input.txt --count 5 --verbose",
    )

    # -------------------------------------------------------------
    # ПОЗИЦИОННЫЕ АРГУМЕНТЫ
    # -------------------------------------------------------------
    # add_argument("name") — обязательный позиционный аргумент.
    # Порядок позиционных аргументов = порядок их объявления.
    parser.add_argument(
        "src",
        help="исходный файл (обязательно)",
    )
    parser.add_argument(
        "dst",
        help="целевой файл (обязательно)",
    )

    # -------------------------------------------------------------
    # ОПЦИОНАЛЬНЫЕ ФЛАГИ (без значения)
    # -------------------------------------------------------------
    # --verbose / -v — булев флаг.
    # action="store_true" — значение True, если флаг указан.
    # action="store_false" — наоборот, True по умолчанию.
    # action="count" — счётчик (-vvv → 3).
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="подробный вывод",
    )

    # -------------------------------------------------------------
    # ОПЦИИ СО ЗНАЧЕНИЕМ
    # -------------------------------------------------------------
    # --count N — опция, принимающая значение.
    # type=int — преобразовать в int.
    # default=1 — значение по умолчанию.
    # help — описание для --help.
    parser.add_argument(
        "-c", "--count",
        type=int,
        default=1,
        help="количество повторов (по умолчанию: %(default)s)",
    )

    # choices — ограничить допустимые значения.
    parser.add_argument(
        "--mode",
        choices=["fast", "safe", "debug"],
        default="safe",
        help="режим работы (по умолчанию: %(default)s)",
    )

    # -------------------------------------------------------------
    # РАЗБОР АРГУМЕНТОВ
    # -------------------------------------------------------------
    # parse_args() — разобрать sys.argv[1:].
    # В демо передаём список явно, чтобы не конфликтовать
    # с аргументами самого скрипта.
    #
    # В реальном коде:
    #   args = parser.parse_args()
    args = parser.parse_args([
        "input.txt", "output.txt",
        "--verbose", "--count", "3", "--mode", "fast",
    ])

    print(f"  src     = {args.src}")
    print(f"  dst     = {args.dst}")
    print(f"  verbose = {args.verbose}")
    print(f"  count   = {args.count}")
    print(f"  mode    = {args.mode}")

    # -------------------------------------------------------------
    # SUBPARSERS — ПОДКОМАНДЫ (как git commit / git push)
    # -------------------------------------------------------------
    # Классический паттерн: разные команды с разными аргументами.
    # parser.add_subparsers(dest="command") — добавить подкоманды.
    # Каждая подкоманда — свой ArgumentParser.
    parser2 = argparse.ArgumentParser(description="Демо подкоманд")
    subparsers = parser2.add_subparsers(dest="command", required=True)

    # Подкоманда "init" — без доп. аргументов.
    p_init = subparsers.add_parser("init", help="инициализация")
    p_init.add_argument("--name", default="default")

    # Подкоманда "build" — со своими аргументами.
    p_build = subparsers.add_parser("build", help="сборка")
    p_build.add_argument("target", help="цель сборки")

    args2 = parser2.parse_args(["build", "release"])
    print(f"\n  подкоманда: {args2.command}")
    print(f"  target    = {args2.target}")

    # -------------------------------------------------------------
    # ОБРАБОТКА ОШИБОК
    # -------------------------------------------------------------
    # Если аргументы неверные, argparse автоматически:
    #   - напечатает ошибку в stderr,
    #   - покажет usage,
    #   - вызовет sys.exit(2).
    #
    # Пример (не выполняем, чтобы не завершить демо):
    #   parser.parse_args([])  # нет обязательных src/dst → ошибка
    print("\n  при неверных аргументах argparse сам вызовет sys.exit(2)")

    # -------------------------------------------------------------
    # --help
    # -------------------------------------------------------------
    # Флаг --help / -h добавляется автоматически.
    # Выводит справку и завершает программу.
    print("  флаг --help / -h добавлен автоматически")


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """Прогоняет все демонстрации подряд."""
    print("=" * 60)
    print("МНОГОПОТОЧНОСТЬ, АСИНХРОННОСТЬ И ОТЛАДКА — ДЕМО")
    print("=" * 60)

    demo_threading_basic()
    demo_multiprocessing()
    demo_asyncio()
    demo_subprocess()
    demo_logging()
    demo_unittest()
    demo_argparse()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    # ВАЖНО: этот guard обязателен для multiprocessing на Windows/macOS.
    # Без него дочерние процессы начнут заново импортировать модуль
    # и запускать main(), что приведёт к ошибкам.
    main()
