# -*- coding: utf-8 -*-
"""
====================================================================
СЕТЬ В PYTHON — ПОДРОБНЫЙ РАЗБОР
====================================================================

Четыре ключевых модуля стандартной библиотеки:

  1. socket   — низкоуровневые сетевые соединения (TCP/UDP)
  2. http     — HTTP-сервер и HTTP-клиент
  3. urllib   — работа с URL: запросы, разбор, ошибки
  4. email    — создание, разбор и отправка писем

Для каждой функции: ЧТО делает, ЗАЧЕМ нужна, КОГДА применять.

Запуск:
    python network_demo.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------

import socket
# socket — низкоуровневый интерфейс к сетевым сокетам.
# Работает с TCP и UDP, позволяет строить клиенты и серверы.

import http.server
import http.client
# http.server — готовые классы для HTTP-сервера (HTTPServer, BaseHTTPRequestHandler).
# http.client — низкоуровневый HTTP-клиент (HTTPConnection).

import urllib.request
import urllib.parse
import urllib.error
# urllib.request — отправка HTTP-запросов (urlopen, Request).
# urllib.parse    — разбор и сборка URL (urlparse, urlencode, quote).
# urllib.error    — исключения (HTTPError, URLError).

import smtplib
# smtplib — отправка писем через SMTP.

from email.message import EmailMessage
from email.parser import BytesParser, Parser
from email.policy import default as email_default
# EmailMessage — удобный конструктор писем (текст, HTML, вложения).
# BytesParser/Parser — разбор существующих писем.
# email.policy.default — современная политика (RFC 5322).

import imaplib
# imaplib — получение писем через IMAP.

import threading
import time
# threading — для запуска сервера в фоне, чтобы демо не блокировалось.
# time — для пауз и таймаутов.

import json
# json — для примера с POST-запросом.


# =====================================================================
# РАЗДЕЛ 1. МОДУЛЬ SOCKET — НИЗКОУРОВНЕВЫЕ СОЕДИНЕНИЯ
# =====================================================================

def demo_socket_tcp_echo() -> None:
    """
    TCP-эхо-сервер и клиент на socket.

    ЗАЧЕМ:
      socket — фундамент всех сетевых протоколов. HTTP, FTP,
      SMTP, WebSocket — всё построено поверх сокетов.
      Понимание socket полезно для отладки, создания
      собственных протоколов и низкоуровневого контроля.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Собственный бинарный протокол (игры, промышленность).
      - Прямая работа с TCP/UDP без HTTP-обёртки.
      - Понимание, как работают библиотеки под капотом.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Для HTTP-запросов — есть urllib/requests.
      - Для высокоуровневых задач — asyncio, aiohttp.
    """
    print("\n" + "=" * 60)
    print("1. МОДУЛЬ SOCKET — TCP-ЭХО")
    print("=" * 60)

    # -------------------------------------------------------------
    # СЕРВЕР
    # -------------------------------------------------------------
    # socket.socket(family, type) — создать сокет.
    #   AF_INET     — IPv4 (AF_INET6 — IPv6).
    #   SOCK_STREAM — TCP (надёжный, с установкой соединения).
    #   SOCK_DGRAM  — UDP (без соединения, «отправил и забыл»).
    #
    # Сервер должен выполнить последовательность:
    #   socket() → bind() → listen() → accept()
    #
    # Клиент — только:
    #   socket() → connect()
    #
    # Это фундаментальное различие: сервер «слушает» порт,
    # клиент «подключается» к нему.

    HOST = "127.0.0.1"   # localhost — только локальные подключения
    PORT = 0             # 0 = ОС сама выберет свободный порт
                         # (удобно для демо, чтобы не конфликтовать)

    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # bind((host, port)) — привязать сокет к адресу и порту.
    # После bind сервер «занимает» порт.
    server_sock.bind((HOST, PORT))

    # Получаем реальный порт, который выбрала ОС.
    actual_port = server_sock.getsockname()[1]
    print(f"  Сервер слушает {HOST}:{actual_port}")

    # listen(backlog) — начать принимать входящие соединения.
    # backlog — размер очереди ожидающих подключений.
    # Без listen() accept() не сработает.
    server_sock.listen(1)

    # Флаг для остановки сервера извне.
    stop_flag = threading.Event()

    def server_loop() -> None:
        """Фоновый поток сервера: принять соединение, получить данные, ответить."""
        # accept() — БЛОКИРУЮЩИЙ вызов: ждёт, пока клиент подключится.
        # Возвращает (conn, addr):
        #   conn — НОВЫЙ сокет для общения с конкретным клиентом.
        #   addr — (host, port) клиента.
        # ВАЖНО: общение идёт через conn, а НЕ через server_sock!
        # server_sock остаётся «слушающим».
        conn, addr = server_sock.accept()
        print(f"  Сервер: подключён {addr}")

        # with conn: — гарантированно закроет сокет при выходе.
        with conn:
            # recv(bufsize) — получить данные (до bufsize байт).
            # Возвращает bytes. Пустая строка b"" = клиент закрыл соединение.
            data = conn.recv(1024)
            print(f"  Сервер получил: {data!r}")

            # sendall(data) — отправить все данные (в отличие от send,
            # который может отправить меньше за раз).
            conn.sendall(data)   # эхо: возвращаем то же самое
            print(f"  Сервер отправил: {data!r}")

    # Запускаем сервер в фоновом потоке, чтобы main не блокировался.
    server_thread = threading.Thread(target=server_loop, daemon=True)
    server_thread.start()

    # Небольшая пауза, чтобы сервер успел встать в accept().
    time.sleep(0.1)

    # -------------------------------------------------------------
    # КЛИЕНТ
    # -------------------------------------------------------------
    # Клиентский сокет создаётся так же.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        # connect((host, port)) — подключиться к серверу.
        # БЛОКИРУЮЩИЙ вызов: ждёт установки соединения или ошибки.
        client.connect((HOST, actual_port))

        # sendall — отправить данные.
        client.sendall(b"Hello, socket!")

        # recv — получить ответ.
        response = client.recv(1024)
        print(f"  Клиент получил: {response!r}")

    # Дожидаемся завершения серверного потока.
    server_thread.join(timeout=1.0)

    # Закрываем слушающий сокет.
    server_sock.close()
    print("  Соединение закрыто.")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    # 1. recv() может вернуть МЕНЬШЕ, чем вы ожидаете.
    #    Для надёжного чтения «до конца» нужен цикл.
    # 2. send() может отправить меньше байт за раз.
    #    sendall() гарантирует отправку всех данных.
    # 3. b"" от recv() означает, что другая сторона закрыла соединение.
    # 4. Сокеты по умолчанию БЛОКИРУЮЩИЕ.
    #    settimeout() задаёт таймаут.


def demo_socket_udp() -> None:
    """
    UDP-сокет: отправка датаграмм без установки соединения.

    ЗАЧЕМ:
      UDP быстрее TCP: нет handshake, нет подтверждений.
      Но доставка НЕ гарантируется: пакет может потеряться,
      прийти дважды или не по порядку.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Стриминг (видео, аудио, игры).
      - DNS-запросы.
      - Метрики/логи (потеря одного пакета не критична).

    ВАЖНО:
      Для UDP сервер и клиент используют SOCK_DGRAM.
      Нет accept()/connect() (connect необязателен).
      Вместо send/recv — sendto/recvfrom с адресом.
    """
    print("\n--- socket: UDP ---")

    HOST = "127.0.0.1"
    PORT = 0

    # UDP-сокет.
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_sock.bind((HOST, PORT))
    actual_port = server_sock.getsockname()[1]

    def udp_server() -> None:
        # recvfrom(bufsize) — получить данные и адрес отправителя.
        data, addr = server_sock.recvfrom(1024)
        print(f"  UDP сервер получил {data!r} от {addr}")
        # sendto(data, addr) — отправить данные обратно по адресу.
        server_sock.sendto(data.upper(), addr)

    thread = threading.Thread(target=udp_server, daemon=True)
    thread.start()
    time.sleep(0.1)

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        # sendto(data, addr) — отправить датаграмму.
        client.sendto(b"hello udp", (HOST, actual_port))
        # recvfrom — получить ответ.
        data, addr = client.recvfrom(1024)
        print(f"  UDP клиент получил {data!r}")

    thread.join(timeout=1.0)
    server_sock.close()


# =====================================================================
# РАЗДЕЛ 2. МОДУЛЬ HTTP — HTTP-СЕРВЕР И КЛИЕНТ
# =====================================================================

def demo_http_server() -> None:
    """
    http.server — простой HTTP-сервер на стандартной библиотеке.

    ЗАЧЕМ:
      Быстро поднять локальный HTTP-сервер: для отладки,
      тестирования, раздачи статики, mock-API.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Локальная разработка (статика, тесты).
      - Простейшие API для внутренних нужд.

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Продакшн! Документация прямо предупреждает:
        «не рекомендуется для production» — только базовая
        проверка безопасности, нет полноценной обработки ошибок.
      - Для реальных API — Flask, FastAPI, Django.
    """
    print("\n" + "=" * 60)
    print("2. МОДУЛЬ HTTP.SERVER")
    print("=" * 60)

    # -------------------------------------------------------------
    # КАСТОМНЫЙ ОБРАБОТЧИК
    # -------------------------------------------------------------
    # BaseHTTPRequestHandler — базовый класс. Он парсит
    # HTTP-запрос и вызывает метод do_<МЕТОД>():
    #   GET  → do_GET()
    #   POST → do_POST()
    #   PUT  → do_PUT() и т.д.
    # Если метода нет — вернёт 501 Not Implemented.

    class Handler(http.server.BaseHTTPRequestHandler):
        """Обработчик: отвечает на GET и POST."""

        def do_GET(self) -> None:
            """Обработка GET-запроса."""
            # self.path — путь запроса (например, "/hello").
            # self.headers — HTTP-заголовки.
            # self.wfile — файл для записи ответа.
            # self.rfile — файл для чтения тела запроса.
            body = json.dumps({"method": "GET", "path": self.path}).encode("utf-8")

            # send_response(code) — статус-строка и стандартные заголовки.
            self.send_response(200)

            # send_header(name, value) — добавить заголовок.
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))

            # end_headers() — завершить блок заголовков.
            self.end_headers()

            # Записать тело ответа.
            self.wfile.write(body)

        def do_POST(self) -> None:
            """Обработка POST-запроса с JSON-телом."""
            # Content-Length — длина тела запроса.
            # Без него не знаем, сколько байт читать.
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length) if length else b""
            try:
                parsed = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                parsed = None

            body = json.dumps({
                "method": "POST",
                "received": parsed,
            }).encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args) -> None:
            """Переопределяем логирование, чтобы не сыпалось в stderr."""
            pass

    # -------------------------------------------------------------
    # ЗАПУСК СЕРВЕРА
    # -------------------------------------------------------------
    # HTTPServer(server_address, handler_class) — создать сервер.
    # server_address = ("", 0) — пустой host = все интерфейсы,
    # порт 0 = ОС выберет свободный.
    httpd = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    host, port = httpd.server_address
    print(f"  HTTP-сервер запущен на http://{host}:{port}")

    # Запускаем serve_forever() в фоновом потоке.
    # serve_forever() — бесконечный цикл обработки запросов.
    # Он БЛОКИРУЮЩИЙ, поэтому в отдельном потоке.
    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()

    # -------------------------------------------------------------
    # КЛИЕНТ: http.client
    # -------------------------------------------------------------
    # http.client.HTTPConnection(host, port) — низкоуровневый клиент.
    # Представляет одно соединение с сервером.
    print("\n  --- http.client: GET ---")
    conn = http.client.HTTPConnection(host, port, timeout=5)
    # request(method, url, body=None, headers={}) — отправить запрос.
    conn.request("GET", "/hello")
    # getresponse() — получить ответ.
    resp = conn.getresponse()
    print(f"  статус: {resp.status} {resp.reason}")
    print(f"  тело:   {resp.read().decode('utf-8')}")
    conn.close()

    print("\n  --- http.client: POST ---")
    conn = http.client.HTTPConnection(host, port, timeout=5)
    payload = json.dumps({"name": "Иван", "age": 30}).encode("utf-8")
    conn.request(
        "POST", "/api",
        body=payload,
        headers={"Content-Type": "application/json"},
    )
    resp = conn.getresponse()
    print(f"  статус: {resp.status}")
    print(f"  тело:   {resp.read().decode('utf-8')}")
    conn.close()

    # Останавливаем сервер.
    httpd.shutdown()
    httpd.server_close()
    print("\n  Сервер остановлен.")


# =====================================================================
# РАЗДЕЛ 3. МОДУЛЬ URLLIB — РАБОТА С URL
# =====================================================================

def demo_urllib_parse() -> None:
    """
    urllib.parse — разбор и сборка URL.

    ЗАЧЕМ:
      URL — не просто строка. Он состоит из схемы, хоста,
      пути, параметров, фрагмента. urllib.parse даёт
      надёжный способ разобрать и собрать его.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Построение URL с query-параметрами (urlencode).
      - Разбор входящего URL на части (urlparse).
      - Кодирование спецсимволов (quote/unquote).
      - Склейка базового URL с относительным (urljoin).
    """
    print("\n" + "=" * 60)
    print("3. МОДУЛЬ URLLIB.PARSE")
    print("=" * 60)

    # -------------------------------------------------------------
    # urlparse — разобрать URL на компоненты
    # -------------------------------------------------------------
    # Возвращает именованный кортеж ParseResult:
    #   scheme   — 'https'
    #   netloc   — 'user:pass@host:port'
    #   path     — '/path'
    #   params   — параметры пути (редко используются)
    #   query    — 'a=1&b=2'
    #   fragment — 'section'
    url = "https://user:pass@example.com:8080/path/to/page?name=Иван&age=30#section"
    parsed = urllib.parse.urlparse(url)
    print(f"\n  urlparse:")
    print(f"    scheme   = {parsed.scheme}")
    print(f"    netloc   = {parsed.netloc}")
    print(f"    path     = {parsed.path}")
    print(f"    query    = {parsed.query}")
    print(f"    fragment = {parsed.fragment}")

    # parse_qs — разобрать query-строку в словарь списков.
    # ВАЖНО: значения ВСЕГДА списки (потому что параметр
    # может повторяться: ?a=1&a=2).
    qs = urllib.parse.parse_qs(parsed.query)
    print(f"    parse_qs = {qs}")

    # parse_qsl — то же, но список пар (сохраняет порядок).
    print(f"    parse_qsl = {urllib.parse.parse_qsl(parsed.query)}")

    # -------------------------------------------------------------
    # urlencode — собрать query-строку из словаря
    # -------------------------------------------------------------
    # Кодирует спецсимволы и кириллицу в %XX.
    params = {"name": "Иван", "age": 30, "city": "Москва"}
    query = urllib.parse.urlencode(params)
    print(f"\n  urlencode: {query}")

    # doseq=True — если значения — списки, разворачивать их.
    params2 = {"tag": ["python", "sql"], "page": 1}
    print(f"  urlencode(doseq=True): {urllib.parse.urlencode(params2, doseq=True)}")

    # -------------------------------------------------------------
    # quote / unquote — процентное кодирование
    # -------------------------------------------------------------
    # quote(s, safe='/') — закодировать строку для использования в URL.
    # safe — символы, которые НЕ кодировать.
    # По умолчанию '/' считается безопасным.
    encoded = urllib.parse.quote("привет мир/путь")
    print(f"\n  quote('привет мир/путь') = {encoded}")

    # unquote — обратное преобразование.
    print(f"  unquote = {urllib.parse.unquote(encoded)}")

    # quote_plus — пробелы заменяются на '+', а не '%20'.
    # Используется для application/x-www-form-urlencoded.
    print(f"  quote_plus('a b') = {urllib.parse.quote_plus('a b')}")

    # -------------------------------------------------------------
    # urljoin — склеить базовый URL с относительным
    # -------------------------------------------------------------
    # Учитывает структуру URL (если относительный начинается с '/',
    # заменяет путь целиком; если с '..' — поднимается на уровень).
    base = "https://example.com/docs/intro.html"
    print(f"\n  urljoin(base, 'page2.html')  = {urllib.parse.urljoin(base, 'page2.html')}")
    print(f"  urljoin(base, '/root.html')  = {urllib.parse.urljoin(base, '/root.html')}")
    print(f"  urljoin(base, '../other/')   = {urllib.parse.urljoin(base, '../other/')}")


def demo_urllib_request() -> None:
    """
    urllib.request — отправка HTTP-запросов.

    ЗАЧЕМ:
      urlopen() — простой способ получить URL (GET/POST)
      без сторонних библиотек.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Простые GET/POST-запросы.
      - Скачивание файлов.
      - Когда нельзя ставить requests (стандартная библиотека).

    КОГДА НЕ ИСПОЛЬЗОВАТЬ:
      - Сложные сценарии (сессии, cookies, ретраи, JSON из коробки) —
        удобнее requests. Но urllib тоже умеет многое.
    """
    print("\n" + "=" * 60)
    print("4. МОДУЛЬ URLLIB.REQUEST")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОСТОЙ GET: urlopen
    # -------------------------------------------------------------
    # urlopen(url) — открыть URL. Возвращает file-like объект
    # (HTTPResponse), у которого есть .read(), .status, .headers.
    #
    # ВАЖНО: urlopen возвращает БАЙТЫ. Их нужно декодировать
    # в строку вручную (кодировка зависит от сайта).
    try:
        with urllib.request.urlopen("https://httpbin.org/get", timeout=5) as resp:
            print(f"\n  GET /get — статус: {resp.status}")
            # .headers — HTTP-заголовки ответа (email.message.Message).
            print(f"  Content-Type: {resp.headers.get('Content-Type')}")
            raw = resp.read()
            # Декодируем: пробуем utf-8, если не вышло — latin-1.
            text = raw.decode("utf-8", errors="replace")
            print(f"  первые 120 символов: {text[:120]!r}")
    except Exception as exc:
        # В реальной среде без интернета запрос упадёт.
        # Ловим URLError/HTTPError и показываем, что это ожидаемо.
        print(f"\n  GET /get — ошибка (ожидаемо без сети): {exc}")

    # -------------------------------------------------------------
    # GET С ПАРАМЕТРАМИ
    # -------------------------------------------------------------
    params = {"q": "python", "page": 2}
    # urlencode превращает dict в query-строку.
    url_with_params = f"https://httpbin.org/get?{urllib.parse.urlencode(params)}"
    print(f"\n  URL с параметрами: {url_with_params}")
    # В реальном коде: urllib.request.urlopen(url_with_params)

    # -------------------------------------------------------------
    # POST С ДАННЫМИ
    # -------------------------------------------------------------
    # Для POST нужно:
    # 1. Закодировать данные (urlencode или json.dumps).
    # 2. Преобразовать в bytes (.encode('utf-8')).
    # 3. Передать в Request(url, data=...).
    data = urllib.parse.urlencode({"name": "Иван", "age": 30}).encode("utf-8")
    req = urllib.request.Request(
        "https://httpbin.org/post",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",   # можно явно указать метод
    )
    print(f"\n  POST-запрос подготовлен: {req.full_url}")
    print(f"  метод: {req.get_method()}")
    # В реальном коде: urllib.request.urlopen(req)

    # -------------------------------------------------------------
    # ПОЛЬЗОВАТЕЛЬСКИЕ ЗАГОЛОВКИ
    # -------------------------------------------------------------
    # Некоторые сайты блокируют запросы без User-Agent.
    # ВАЖНО: не выдавайте себя за браузер без необходимости.
    req_ua = urllib.request.Request(
        "https://httpbin.org/user-agent",
        headers={"User-Agent": "MyApp/1.0 (contact@example.com)"},
    )
    print(f"\n  заголовки: {req_ua.headers}")

    # -------------------------------------------------------------
    # ОБРАБОТКА ОШИБОК
    # -------------------------------------------------------------
    # HTTPError — сервер вернул код 4xx/5xx.
    #   .code — код ошибки (404, 500).
    #   .reason — текст («Not Found»).
    #   .read() — тело ответа с ошибкой.
    # URLError — ошибка соединения (нет сети, DNS не резолвится).
    print("\n  --- обработка ошибок ---")
    try:
        urllib.request.urlopen("https://httpbin.org/status/404", timeout=5)
    except urllib.error.HTTPError as exc:
        print(f"  HTTPError: {exc.code} {exc.reason}")
    except urllib.error.URLError as exc:
        print(f"  URLError: {exc.reason}")
    except Exception as exc:
        print(f"  другая ошибка: {exc}")


# =====================================================================
# РАЗДЕЛ 4. МОДУЛЬ EMAIL — СОЗДАНИЕ, РАЗБОР И ОТПРАВКА ПИСЕМ
# =====================================================================

def demo_email_create() -> None:
    """
    email.message.EmailMessage — создание писем.

    ЗАЧЕМ:
      Email — это не просто текст. Это MIME-структура:
      заголовки, кодировки, вложения, HTML + plain-версии.
      EmailMessage берёт всю сложность на себя.

    КОГДА ИСПОЛЬЗОВАТЬ:
      - Отправка писем через smtplib.
      - Создание .eml-файлов.
      - Тестирование почтовых сценариев.
    """
    print("\n" + "=" * 60)
    print("5. МОДУЛЬ EMAIL — СОЗДАНИЕ ПИСЕМ")
    print("=" * 60)

    # -------------------------------------------------------------
    # ПРОСТОЕ ТЕКСТОВОЕ ПИСЬМО
    # -------------------------------------------------------------
    # EmailMessage() — контейнер письма.
    msg = EmailMessage()

    # Заголовки — как в dict: msg['Имя'] = 'значение'.
    msg["Subject"] = "Привет из Python"
    msg["From"] = "Иван <ivan@example.com>"
    msg["To"] = "Мария <maria@example.com>"

    # set_content(text) — установить тело письма.
    # Автоматически определяет кодировку и Content-Type.
    msg.set_content("Привет!\n\nЭто тестовое письмо из Python.")

    print(f"  From:    {msg['From']}")
    print(f"  To:      {msg['To']}")
    print(f"  Subject: {msg['Subject']}")
    print(f"\n  --- as_string() (готовое к отправке) ---")
    print(msg.as_string())

    # -------------------------------------------------------------
    # ПИСЬМО С HTML И PLAIN-АЛЬТЕРНАТИВОЙ
    # -------------------------------------------------------------
    # Многие клиенты не показывают HTML — им нужна plain-версия.
    # add_alternative() добавляет альтернативное представление.
    msg_html = EmailMessage()
    msg_html["Subject"] = "HTML-письмо"
    msg_html["From"] = "ivan@example.com"
    msg_html["To"] = "maria@example.com"

    # Сначала plain-версия (обязательно ПЕРВОЙ!).
    msg_html.set_content("Привет! Это plain-версия.")
    # Потом HTML-версия.
    msg_html.add_alternative(
        "<h1>Привет!</h1><p>Это <b>HTML</b>-версия.</p>",
        subtype="html",
    )
    print("\n  --- HTML + plain ---")
    print(f"  Content-Type: {msg_html.get_content_type()}")
    print(f"  количество частей: {len(msg_html.get_payload())}")

    # -------------------------------------------------------------
    # ПИСЬМО С ВЛОЖЕНИЕМ
    # -------------------------------------------------------------
    # add_attachment(data, maintype=, subtype=, filename=)
    # data — bytes содержимого файла.
    # maintype/subtype — MIME-тип (image/png, application/pdf).
    # filename — имя файла, которое увидит получатель.
    msg_att = EmailMessage()
    msg_att["Subject"] = "С вложением"
    msg_att["From"] = "ivan@example.com"
    msg_att["To"] = "maria@example.com"
    msg_att.set_content("Смотри вложение.")

    # Пример: добавляем «файл» (в реальном коде — open(path, 'rb').read()).
    fake_pdf = b"%PDF-1.4 fake content"
    msg_att.add_attachment(
        fake_pdf,
        maintype="application",
        subtype="pdf",
        filename="report.pdf",
    )
    print("\n  --- с вложением ---")
    print(f"  Content-Type: {msg_att.get_content_type()}")
    print(f"  части: {[p.get_content_type() for p in msg_att.walk()]}")

    # -------------------------------------------------------------
    # АДРЕСА: email.utils
    # -------------------------------------------------------------
    # Для сложных адресов (с именем, комментарием) удобно
    # использовать formataddr / parseaddr.
    from email.utils import formataddr, parseaddr

    # formataddr((name, address)) — собрать адрес с именем.
    formatted = formataddr(("Иван Петров", "ivan@example.com"))
    print(f"\n  formataddr: {formatted}")

    # parseaddr(address) — разобрать адрес на (name, address).
    name, addr = parseaddr("Иван Петров <ivan@example.com>")
    print(f"  parseaddr: name={name!r}, addr={addr!r}")


def demo_email_parse() -> None:
    """
    email.parser — разбор существующих писем.

    ЗАЧЕМ:
      Прочитать .eml-файл, полученное письмо или сырой
      MIME-документ: извлечь заголовки, тело, вложения.
    """
    print("\n" + "=" * 60)
    print("6. МОДУЛЬ EMAIL.PARSER — РАЗБОР ПИСЕМ")
    print("=" * 60)

    raw_email = (
        "From: Иван <ivan@example.com>\n"
        "To: Мария <maria@example.com>\n"
        "Subject: Тестовое письмо\n"
        "Content-Type: text/plain; charset=utf-8\n"
        "\n"
        "Привет! Это тело письма."
    )

    # Parser().parsestr(s) — разобрать строку.
    # BytesParser().parsebytes(b) — разобрать байты.
    # policy=default — современная политика (RFC 5322).
    msg = Parser(policy=email_default).parsestr(raw_email)

    print(f"  From:    {msg['From']}")
    print(f"  To:      {msg['To']}")
    print(f"  Subject: {msg['Subject']}")

    # get_content() — получить тело как строку (или bytes).
    # В отличие от get_payload(), корректно декодирует
    # Content-Transfer-Encoding.
    body = msg.get_content()
    print(f"  тело:    {body!r}")

    # -------------------------------------------------------------
    # РАЗБОР АДРЕСОВ
    # -------------------------------------------------------------
    # msg['From'] — не просто строка, а специальный объект AddressHeader.
    # У него есть .addresses — список адресов.
    from_addr = msg["From"]
    print(f"\n  адрес отправителя:")
    print(f"    display_name = {from_addr.addresses[0].display_name!r}")
    print(f"    username     = {from_addr.addresses[0].username!r}")
    print(f"    domain       = {from_addr.addresses[0].domain!r}")

    # -------------------------------------------------------------
    # ОБХОД MIME-ЧАСТЕЙ
    # -------------------------------------------------------------
    # walk() — итератор по всем частям письма (рекурсивно).
    # Полезно для извлечения вложений.
    print(f"\n  MIME-структура (walk):")
    for part in msg.walk():
        print(f"    {part.get_content_type()} "
              f"(disposition={part.get_content_disposition()})")


def demo_email_smtp_imaplib() -> None:
    """
    smtplib — отправка писем; imaplib — получение.

    ВАЖНО:
      Для реальной работы нужны:
      - SMTP-сервер (отправка): smtp.gmail.com:587 и т.п.
      - IMAP-сервер (получение): imap.gmail.com:993 и т.п.
      - Учётные данные (логин + пароль/токен).
      Здесь показан ТОЛЬКО синтаксис — без реального подключения.
    """
    print("\n" + "=" * 60)
    print("7. SMTPLIB / IMAPLIB — ОТПРАВКА И ПОЛУЧЕНИЕ")
    print("=" * 60)

    # -------------------------------------------------------------
    # SMTP: ОТПРАВКА
    # -------------------------------------------------------------
    # smtplib.SMTP(host, port) — подключиться к SMTP-серверу.
    # Типичные порты:
    #   587 — STARTTLS (рекомендуется)
    #   465 — SSL/TLS (устаревающий)
    #   25  — без шифрования (не использовать!)
    #
    # Псевдокод (не выполняется без реального сервера):
    #
    #   server = smtplib.SMTP("smtp.example.com", 587, timeout=10)
    #   server.starttls()                  # включить шифрование
    #   server.login("user", "password")   # аутентификация
    #   server.send_message(msg)           # отправить EmailMessage
    #   server.quit()                      # закрыть соединение

    print("  smtplib: синтаксис (не выполняется):")
    print("    server = smtplib.SMTP('smtp.example.com', 587)")
    print("    server.starttls()")
    print("    server.login('user', 'password')")
    print("    server.send_message(msg)")
    print("    server.quit()")

    # ВАЖНО: для Gmail и многих других сервисов нужен
    # «пароль приложения» (app password), а не обычный пароль.
    # Обычный пароль не сработает при включённой 2FA.

    # -------------------------------------------------------------
    # IMAP: ПОЛУЧЕНИЕ
    # -------------------------------------------------------------
    # imaplib.IMAP4_SSL(host, port) — подключиться по SSL.
    # Порт 993 — стандартный для IMAP over SSL.
    #
    #   mail = imaplib.IMAP4_SSL("imap.example.com")
    #   mail.login("user", "password")
    #   mail.select("inbox")                # выбрать папку
    #   typ, data = mail.search(None, "ALL") # все письма
    #   for num in data[0].split():
    #       typ, msg_data = mail.fetch(num, "(RFC822)")
    #       raw = msg_data[0][1]            # байты письма
    #       msg = BytesParser(policy=default).parsebytes(raw)
    #       ...
    #   mail.logout()

    print("\n  imaplib: синтаксис (не выполняется):")
    print("    mail = imaplib.IMAP4_SSL('imap.example.com')")
    print("    mail.login('user', 'password')")
    print("    mail.select('inbox')")
    print("    typ, data = mail.search(None, 'ALL')")
    print("    mail.logout()")

    # -------------------------------------------------------------
    # ВАЖНО ЗНАТЬ
    # -------------------------------------------------------------
    # 1. Пароли НЕ храните в коде! Используйте переменные
    #    окружения или секреты (secrets, keyring).
    # 2. Gmail/Outlook требуют app password при 2FA.
    # 3. Ограничивайте частоту отправки: спам-фильтры
    #    заблокируют аккаунт при массовой рассылке.
    # 4. Для production-рассылок используйте сервисы
    #    (SendGrid, Mailgun, SES), а не личный SMTP.


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================

def main() -> None:
    """Прогоняет все демонстрации подряд."""
    print("=" * 60)
    print("СЕТЕВЫЕ МОДУЛИ PYTHON — ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    demo_socket_tcp_echo()
    demo_socket_udp()
    demo_http_server()
    demo_urllib_parse()
    demo_urllib_request()
    demo_email_create()
    demo_email_parse()
    demo_email_smtp_imaplib()

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")
    print("=" * 60)


if __name__ == "__main__":
    main()
