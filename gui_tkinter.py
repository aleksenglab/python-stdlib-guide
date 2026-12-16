# -*- coding: utf-8 -*-
"""
====================================================================
ДЕМОНСТРАЦИОННОЕ ПРИЛОЖЕНИЕ НА TKINTER
====================================================================

Цель файла — показать ВСЕ основные приёмы работы с Tkinter в одном
рабочем примере, с подробными пояснениями прямо в коде.

Запуск:  python gui_tkinter.py
====================================================================
"""

# ---------------------------------------------------------------------
# ИМПОРТЫ
# ---------------------------------------------------------------------
import tkinter as tk
# tk — базовый модуль Tkinter. В нём живут:
#   tk.Tk        — главное окно приложения
#   tk.Menu      — верхнее меню
#   tk.Text      — многострочное поле ввода
#   tk.Listbox   — список
#   tk.Canvas    — холст для рисования
#   tk.StringVar / IntVar / DoubleVar / BooleanVar — «реактивные» переменные
#   tk.TclError  — исключение, которое Tkinter бросает при ошибках

from tkinter import ttk
# ttk — «тематические» виджеты (Themed Tk). В отличие от tk.*,
# они выглядят современно и поддерживают смену темы.
# Примеры: ttk.Button, ttk.Entry, ttk.Label, ttk.Notebook, ttk.Treeview.

from tkinter import messagebox
# messagebox — готовые модальные диалоги: showinfo, showwarning,
# showerror, askyesno, askokcancel и т.д.

from tkinter import filedialog
# filedialog — диалоги выбора файлов:
#   askopenfilename  — «открыть файл»
#   asksaveasfilename — «сохранить как»
#   askdirectory      — «выбрать папку»

from tkinter import colorchooser
# colorchooser — диалог выбора цвета (askcolor)


# =====================================================================
# КЛАСС ПРИЛОЖЕНИЯ
# =====================================================================
class DemoApp:
    """
    Главный класс приложения.

    Зачем класс, а не просто набор функций?
    - Удобно хранить состояние (виджеты, переменные) в одном месте.
    - Обработчики (callbacks) получают доступ к self.* без глобальных
      переменных.
    - Структура кода становится понятной: методы сгруппированы по смыслу.
    """

    # ----------------------------------------------------------------
    # КОНСТРУКТОР
    # ----------------------------------------------------------------
    def __init__(self, root: tk.Tk) -> None:
        """
        Инициализация приложения.

        Параметры
        ---------
        root : tk.Tk
            Главное окно, созданное в main(). Мы его «настраиваем»:
            задаём заголовок, размер, минимальный размер.
        """
        # Сохраняем ссылку на окно в self, чтобы другие методы могли
        # им пользоваться (например, root.after() в анимации).
        self.root = root

        # Заголовок окна (виден в строке заголовка ОС и на панели задач).
        self.root.title("Tkinter: демонстрация возможностей")

        # Начальный размер окна: "ширинаxвысота" в пикселях.
        self.root.geometry("900x650")

        # Минимальный размер окна. Пользователь не сможет сжать окно
        # меньше, чтобы интерфейс не «ломался».
        self.root.minsize(700, 500)

        # При закрытии окна крестиком вызываем свой обработчик,
        # а не стандартный (он просто закрывает окно). Это позволяет
        # спросить подтверждение или сохранить данные.
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # -----------------------------------------------------------
        # РЕАКТИВНЫЕ ПЕРЕМЕННЫЕ
        # -----------------------------------------------------------
        # «Реактивные» = привязанные к виджетам. Когда пользователь
        # что-то вводит/двигает, значение переменной меняется само,
        # и наоборот — если изменить переменную в коде, виджет обновится.

        # StringVar — строка. Привязана к Entry имени.
        self.name_var = tk.StringVar(value="")

        # IntVar — целое число. Привязана к Spinbox возраста.
        self.age_var = tk.IntVar(value=18)

        # StringVar для выбора цвета из выпадающего списка.
        self.color_var = tk.StringVar(value="красный")

        # BooleanVar — True/False. Для флажка «Согласен».
        self.agree_var = tk.BooleanVar(value=False)

        # StringVar для выбора пола (радиокнопки).
        self.gender_var = tk.StringVar(value="m")

        # DoubleVar — число с плавающей точкой. Ползунок громкости.
        self.scale_var = tk.DoubleVar(value=50.0)

        # DoubleVar для прогресс-бара (от 0 до 100).
        self.progress_var = tk.DoubleVar(value=0.0)

        # StringVar для строки состояния внизу окна.
        self.status_var = tk.StringVar(value="Готово")

        # -----------------------------------------------------------
        # СБОРКА ИНТЕРФЕЙСА
        # -----------------------------------------------------------
        # Разбиваем на отдельные методы, чтобы __init__ оставался
        # читаемым. Порядок важен: меню должно быть до виджетов? Нет,
        # но статус-бар прижимается к низу — его удобно создавать
        # ПОСЛЕ вкладок, чтобы pack корректно распределил место.
        self._build_menu()        # верхнее меню
        self._build_notebook()    # вкладки с содержимым
        self._build_statusbar()   # нижняя строка состояния

    # =================================================================
    # ПОСТРОЕНИЕ ИНТЕРФЕЙСА
    # =================================================================

    def _build_menu(self) -> None:
        """
        Создаёт верхнее меню (Файл / Правка / Справка).

        Как устроено меню в Tkinter:
        1. Menu — контейнер верхнего уровня (прикрепляется к окну).
        2. В нём — подменю (add_cascade).
        3. В каждом подменю — пункты (add_command) и разделители
           (add_separator).
        """
        # tearoff=0 убирает «отстёгиваемое» подменю: в старом Tk
        # меню можно было «оторвать» в отдельное окно пунктирной
        # линией сверху. Нам это не нужно.
        menubar = tk.Menu(self.root)

        # ---------- Подменю «Файл» ----------
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Открыть файл…", command=self._on_open)
        # label  — текст пункта;
        # command — функция, которая вызовется при клике.
        file_menu.add_command(label="Сохранить как…", command=self._on_save)
        # Разделитель — горизонтальная черта между группами пунктов.
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self._on_close)

        # add_cascade — добавляет подменю в menubar.
        # label — название подменю, menu — сам объект Menu.
        menubar.add_cascade(label="Файл", menu=file_menu)

        # ---------- Подменю «Правка» ----------
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Очистить лог", command=self._on_clear_log)
        menubar.add_cascade(label="Правка", menu=edit_menu)

        # ---------- Подменю «Справка» ----------
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._on_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        # Прикрепляем готовое меню к окну.
        # config(menu=...) — то же, что configure(menu=...).
        self.root.config(menu=menubar)

    def _build_notebook(self) -> None:
        """
        Создаёт ttk.Notebook — контейнер со вкладками (как в браузере).

        Notebook умеет переключать вкладки сам: щёлкаешь по корешку —
        показывается соответствующее содержимое. Нам нужно только
        добавить Frame'ы (add) и наполнить их виджетами.
        """
        # Notebook вставляется в корневое окно.
        self.notebook = ttk.Notebook(self.root)

        # pack: fill="both" — растянуть по обеим осям,
        # expand=True — занять всё доступное пространство,
        # padx/pady — внешние отступы (в пикселях).
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        # ---------- Вкладка 1: Основные виджеты ----------
        # padding=10 — внутренний отступ содержимого вкладки от её края.
        tab_basic = ttk.Frame(self.notebook, padding=10)
        # add(frame, text=...) — добавляет вкладку с подписью на корешке.
        self.notebook.add(tab_basic, text="Основные виджеты")
        # Наполняем её в отдельном методе — так код читаемее.
        self._build_basic_tab(tab_basic)

        # ---------- Вкладка 2: Списки и таблицы ----------
        tab_lists = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_lists, text="Списки и таблицы")
        self._build_lists_tab(tab_lists)

        # ---------- Вкладка 3: Холст ----------
        tab_canvas = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_canvas, text="Холст")
        self._build_canvas_tab(tab_canvas)

        # ---------- Вкладка 4: Лог ----------
        tab_log = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_log, text="Лог")
        self._build_log_tab(tab_log)

    def _build_basic_tab(self, parent: ttk.Frame) -> None:
        """
        Вкладка «Основные виджеты».

        Здесь показаны Label, Entry, Spinbox, Combobox, Radiobutton,
        Checkbutton, Scale, Button, Progressbar, Text + Scrollbar.
        Используется менеджер компоновки grid.

        Почему grid, а не pack?
        - Мы хотим «табличную» структуру: слева подписи, справа поля.
        - grid(row=, column=) — это как ячейки в таблице.
        - В рамках одного контейнера нельзя смешивать grid и pack —
          Tkinter «зависнет» или выдаст ошибку. Здесь мы полностью
          используем grid.
        """
        # columnconfigure(parent, index, weight) — настраивает колонку.
        # weight=1 делает колонку 1 растягивающейся (растёт вместе
        # с окном). У колонки 0 вес по умолчанию 0 — она «прижата»
        # к своему содержимому.
        parent.columnconfigure(1, weight=1)

        # -----------------------------------------------------------
        # LABEL + ENTRY
        # -----------------------------------------------------------
        # ttk.Label — просто текст. sticky="w" = прижать к западу (лево).
        # pady=4 — вертикальный отступ в пикселях.
        ttk.Label(parent, text="Имя:").grid(row=0, column=0, sticky="w", pady=4)

        # ttk.Entry — однострочное поле ввода.
        # textvariable — привязка к StringVar: значение в поле и в
        # переменной синхронизированы.
        # width=30 — ширина в символах (не пикселях).
        # sticky="ew" = растянуть по горизонтали на всю колонку.
        self.name_entry = ttk.Entry(parent, textvariable=self.name_var, width=30)
        self.name_entry.grid(row=0, column=1, sticky="ew", pady=4)

        # bind — привязка события к виджету.
        # "<Return>" — нажатие Enter, когда фокус в этом поле.
        # lambda e: ... — анонимная функция; параметр e — объект события
        # (с полями widget, x, y, keysym и т.д.).
        self.name_entry.bind("<Return>", lambda e: self._log("Нажат Enter в поле имени"))

        # -----------------------------------------------------------
        # SPINBOX — числовое поле с кнопками «+/-»
        # -----------------------------------------------------------
        ttk.Label(parent, text="Возраст:").grid(row=1, column=0, sticky="w", pady=4)
        # from_=1, to=120 — диапазон значений.
        # textvariable=self.age_var — привязка к IntVar (преобразует
        # строку из поля в int автоматически).
        self.age_spin = ttk.Spinbox(
            parent, from_=1, to=120, textvariable=self.age_var, width=10
        )
        self.age_spin.grid(row=1, column=1, sticky="w", pady=4)

        # -----------------------------------------------------------
        # COMBOBOX — выпадающий список
        # -----------------------------------------------------------
        ttk.Label(parent, text="Любимый цвет:").grid(row=2, column=0, sticky="w", pady=4)
        # values — список вариантов.
        # state="readonly" запрещает ручной ввод, разрешает только
        # выбор из списка. Без этого пользователь мог бы вписать что угодно.
        self.color_combo = ttk.Combobox(
            parent,
            textvariable=self.color_var,
            values=("красный", "зелёный", "синий", "жёлтый"),
            state="readonly",
            width=20,
        )
        self.color_combo.grid(row=2, column=1, sticky="w", pady=4)

        # -----------------------------------------------------------
        # RADIOBUTTON — взаимоисключающий выбор
        # -----------------------------------------------------------
        ttk.Label(parent, text="Пол:").grid(row=3, column=0, sticky="w", pady=4)
        # Отдельный Frame, чтобы обе радиокнопки стояли в ряд и не
        # занимали две разные ячейки grid.
        radio_frame = ttk.Frame(parent)
        radio_frame.grid(row=3, column=1, sticky="w", pady=4)

        # Все радиокнопки одной группы должны иметь ОДНУ переменную
        # (variable=) и РАЗНЫЕ значения (value=). Тогда выбор одной
        # автоматически снимает остальные.
        ttk.Radiobutton(
            radio_frame, text="Мужской",
            variable=self.gender_var, value="m"
        ).pack(side="left")

        # padx=(8, 0) — отступ 8 пикселей слева и 0 справа.
        ttk.Radiobutton(
            radio_frame, text="Женский",
            variable=self.gender_var, value="f"
        ).pack(side="left", padx=(8, 0))

        # -----------------------------------------------------------
        # CHECKBUTTON — флажок (независимый выбор)
        # -----------------------------------------------------------
        # variable=self.agree_var — привязан к BooleanVar.
        # True = галочка стоит, False = не стоит.
        ttk.Checkbutton(
            parent,
            text="Согласен с правилами",
            variable=self.agree_var,
        ).grid(row=4, column=1, sticky="w", pady=4)

        # -----------------------------------------------------------
        # SCALE — ползунок
        # -----------------------------------------------------------
        ttk.Label(parent, text="Громкость:").grid(row=5, column=0, sticky="w", pady=4)
        self.scale = ttk.Scale(
            parent,
            from_=0, to=100,           # диапазон
            orient="horizontal",       # горизонтальный (можно "vertical")
            variable=self.scale_var,   # привязка к DoubleVar
            # command вызывается ПРИ КАЖДОМ изменении значения.
            # Важно: Scale передаёт в command текущее значение как
            # строку (даже если переменная — DoubleVar). Поэтому
            # в обработчике делаем float(value).
            command=self._on_scale_change,
        )
        # sticky="ew" — ползунок растягивается по колонке 1.
        self.scale.grid(row=5, column=1, sticky="ew", pady=4)

        # Отдельная метка, чтобы показывать текущее значение крупно.
        self.scale_label = ttk.Label(parent, text="50")
        self.scale_label.grid(row=5, column=2, padx=(8, 0))

        # -----------------------------------------------------------
        # КНОПКИ
        # -----------------------------------------------------------
        # Три кнопки в один ряд. Удобно положить их в отдельный Frame
        # и упаковать через pack(side="left"), чтобы шли слева направо.
        btn_frame = ttk.Frame(parent)
        # columnspan=3 — занять три колонки (0..2).
        btn_frame.grid(row=6, column=0, columnspan=3, sticky="w", pady=(16, 4))

        # command — вызывается по клику. Обратите внимание: без скобок!
        # Если написать self._on_greet(), функция ВЫЗОВЕТСЯ сразу при
        # сборке интерфейса, а не по клику. Это классическая ошибка.
        ttk.Button(btn_frame, text="Поздороваться",
                   command=self._on_greet).pack(side="left")
        ttk.Button(btn_frame, text="Выбрать цвет",
                   command=self._on_choose_color).pack(side="left", padx=8)
        ttk.Button(btn_frame, text="Показать инфо",
                   command=self._on_show_info).pack(side="left")

        # -----------------------------------------------------------
        # PROGRESSBAR — индикатор прогресса
        # -----------------------------------------------------------
        ttk.Label(parent, text="Прогресс:").grid(row=7, column=0, sticky="w", pady=(16, 4))
        # maximum=100 — верхняя граница.
        # variable=self.progress_var — управляем значением через переменную.
        self.progress = ttk.Progressbar(
            parent, variable=self.progress_var, maximum=100
        )
        self.progress.grid(row=7, column=1, sticky="ew", pady=(16, 4))

        ttk.Button(
            parent, text="Запустить", command=self._run_progress
        ).grid(row=7, column=2, padx=(8, 0), pady=(16, 4))

        # -----------------------------------------------------------
        # TEXT + SCROLLBAR — многострочное поле со скроллом
        # -----------------------------------------------------------
        # sticky="nw" = прижать к северо-западу (верх-лево). Нужно,
        # потому что Text многострочный и «верхом» совпадает с меткой.
        ttk.Label(parent, text="Заметка:").grid(row=8, column=0, sticky="nw", pady=4)

        # tk.Text (не ttk — в ttk нет Text).
        # height=5 — пять строк видимой высоты.
        # wrap="word" — перенос по словам (альтернативы: "char", "none").
        self.text = tk.Text(parent, height=5, wrap="word")
        self.text.grid(row=8, column=1, columnspan=2, sticky="ew", pady=4)

        # Скроллбар: command=text.yview — скроллбар двигает содержимое
        # текстового поля. yscrollcommand=scroll.set — наоборот, поле
        # сообщает скроллбару свою позицию прокрутки. Двусторонняя связь.
        text_scroll = ttk.Scrollbar(parent, orient="vertical", command=self.text.yview)
        text_scroll.grid(row=8, column=3, sticky="ns", pady=4)
        self.text.configure(yscrollcommand=text_scroll.set)

    def _build_lists_tab(self, parent: ttk.Frame) -> None:
        """
        Вкладка «Списки и таблицы».

        Listbox — простой список строк.
        Treeview — таблица с колонками (умеет иерархию, но здесь
        используем плоский режим).
        """
        # Левый блок — Listbox. LabelFrame — рамка с заголовком.
        left = ttk.LabelFrame(parent, text="Listbox")
        # fill="both", expand=True — занять всю доступную площадь
        # своего «полу-окна»; padx=(0, 8) — отступ справа 8px.
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        # Listbox — стандартный (tk, а не ttk).
        self.listbox = tk.Listbox(left, height=10)
        self.listbox.pack(fill="both", expand=True, padx=4, pady=4)

        # insert("end", элемент) — добавить в конец списка.
        # Можно передать сразу несколько: insert("end", "A", "B", "C").
        for item in ("Альфа", "Бета", "Гамма", "Дельта"):
            self.listbox.insert("end", item)

        # bind двойного клика: "<Double-Button-1>" = двойной клик
        # левой кнопкой мыши. Одиночный был бы "<Button-1>".
        self.listbox.bind("<Double-Button-1>", self._on_list_double_click)

        # Правый блок — Treeview (таблица).
        right = ttk.LabelFrame(parent, text="Treeview")
        right.pack(side="left", fill="both", expand=True)

        # columns — имена колонок (не заголовки, а внутренние id).
        # show="headings" скрывает колонку "#0" (дерево иерархии),
        # оставляя только наши колонки.
        columns = ("id", "name", "status")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", height=10)

        # heading(col, text=) — текст заголовка колонки.
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Имя")
        self.tree.heading("status", text="Статус")

        # column(col, width=, anchor=) — ширина и выравнивание.
        # anchor="center" — по центру ячейки.
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=150)
        self.tree.column("status", width=100, anchor="center")

        # insert(parent, index, values=...) — добавляет строку.
        # "" (пустая строка) — корневой уровень; "end" — в конец.
        # values — кортеж значений ячеек.
        for i, (name, status) in enumerate(
            [("Иван", "Активен"), ("Мария", "Отключён"), ("Пётр", "Активен")],
            start=1
        ):
            self.tree.insert("", "end", values=(i, name, status))

        self.tree.pack(fill="both", expand=True, padx=4, pady=4)

        # Виртуальное событие "<<TreeviewSelect>>" — генерируется
        # самим Treeview при выборе строки (пользователем или программно).
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def _build_canvas_tab(self, parent: ttk.Frame) -> None:
        """
        Вкладка «Холст».

        Canvas — область для рисования: линии, прямоугольники, овалы,
        текст, картинки. Здесь нарисуем несколько фигур и будем
        ставить красные точки по клику.
        """
        # bg — белый фон (по умолчанию серый, некрасиво).
        # highlightthickness — толщина рамки фокуса (когда холст активен).
        # highlightbackground — цвет этой рамки в обычном состоянии.
        self.canvas = tk.Canvas(
            parent, bg="white",
            highlightthickness=1, highlightbackground="#cccccc"
        )
        self.canvas.pack(fill="both", expand=True)

        # create_rectangle(x1, y1, x2, y2) — прямоугольник по углам
        # (x1,y1) — верхний левый, (x2,y2) — нижний правый.
        # fill — заливка, outline — контур, width — толщина контура.
        self.canvas.create_rectangle(
            20, 20, 200, 120,
            fill="#cfe8ff", outline="#3366cc", width=2
        )

        # create_oval — овал, вписанный в прямоугольник (x1, y1, x2, y2).
        # Если прямоугольник квадратный — получится круг.
        self.canvas.create_oval(
            240, 20, 420, 120,
            fill="#ffe0b2", outline="#cc7a00", width=2
        )

        # create_line — линия от (x1,y1) к (x2,y2).
        # dash=(5, 3) — пунктир: 5 пикселей штрих, 3 — пропуск.
        self.canvas.create_line(20, 160, 420, 160, fill="gray", dash=(5, 3))

        # create_text(x, y, text=...) — текст с «якорем» в точке (x,y)
        # по умолчанию центрируется.
        self.canvas.create_text(
            220, 200,
            text="Это холст Tkinter",
            font=("Arial", 14, "bold")
        )

        # Клик левой кнопкой по холсту -> рисуем точку.
        # event.x, event.y — координаты клика относительно холста.
        self.canvas.bind("<Button-1>", self._on_canvas_click)

    def _build_log_tab(self, parent: ttk.Frame) -> None:
        """
        Вкладка «Лог» — куда складываем сообщения о действиях.

        Text держим в режиме "disabled" (только чтение), чтобы
        пользователь не мог в него печатать. Перед записью включаем
        "normal", после — обратно в "disabled". Такой приём часто
        используется для «журналов».
        """
        self.log_text = tk.Text(parent, state="disabled", wrap="word")
        self.log_text.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(parent, orient="vertical", command=self.log_text.yview)
        scroll.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=scroll.set)

    def _build_statusbar(self) -> None:
        """
        Строка состояния внизу окна.

        Мы упаковываем её ПОСЛЕ вкладок, чтобы она «прижалась» к низу.
        В pack(side="bottom") виджет встаёт у нижнего края, а всё,
        что упаковано раньше, остаётся выше.
        """
        # relief="sunken" — «утопленная» рамка, выглядит как строка статуса.
        # anchor="w" — текст прижат к левому краю.
        # padding=(6, 2) — внутренние отступы (6px по горизонтали, 2px по вертикали).
        status = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief="sunken",
            anchor="w",
            padding=(6, 2),
        )
        status.pack(side="bottom", fill="x")

    # =================================================================
    # ОБРАБОТЧИКИ СОБЫТИЙ
    # =================================================================

    def _log(self, msg: str) -> None:
        """
        Добавляет строку в лог-вкладку и обновляет строку состояния.

        Почему отдельный метод? Все обработчики вызывают _log — так
        проще гарантировать одинаковое поведение (переключение
        state, прокрутка вниз, обновление статуса).
        """
        # Включаем возможность записи.
        self.log_text.configure(state="normal")

        # insert("end", ...) — добавить в конец текста.
        # "\n" в конце — чтобы следующее сообщение было на новой строке.
        self.log_text.insert("end", msg + "\n")

        # see("end") — прокрутить Text так, чтобы конец был виден.
        self.log_text.see("end")

        # Возвращаем «только чтение».
        self.log_text.configure(state="disabled")

        # Показываем то же сообщение в строке состояния.
        self.status_var.set(msg)

    def _on_greet(self) -> None:
        """
        Кнопка «Поздороваться».

        Показывает messagebox с приветствием и сохраняет событие в лог.
        """
        # .get() у StringVar возвращает текущее значение.
        # .strip() убирает пробелы по краям.
        # Если пусто — подставляем «незнакомец».
        name = self.name_var.get().strip() or "незнакомец"

        # .get() у IntVar возвращает уже int (Tkinter сам конвертирует).
        age = self.age_var.get()

        # Пол — StringVar, у нас "m" или "f".
        gender = "мужчина" if self.gender_var.get() == "m" else "женщина"

        # messagebox.showinfo(title, message) — модальное окно
        # с иконкой «i». Программа ждёт, пока пользователь закроет окно.
        # \n внутри строки = перевод строки.
        messagebox.showinfo(
            "Приветствие",
            f"Привет, {name}!\nВозраст: {age}\nПол: {gender}",
        )
        # Дублируем в лог.
        self._log(f"Приветствие: {name}, {age}, {gender}")

    def _on_choose_color(self) -> None:
        """
        Диалог выбора цвета (colorchooser) + смена фона холста.

        askcolor возвращает кортеж из двух элементов:
        ((r, g, b), '#rrggbb') — если пользователь выбрал цвет;
        (None, None) — если нажал «Отмена».
        """
        # Берём второй элемент (hex-строку), но сначала проверяем,
        # что пользователь не отменил выбор.
        color = colorchooser.askcolor(title="Выберите цвет")[1]
        if color:  # None — пользователь отменил
            self._log(f"Выбран цвет: {color}")
            # configure(bg=...) — то же, что config(bg=...).
            # Меняет фон холста.
            self.canvas.configure(bg=color)

    def _on_show_info(self) -> None:
        """
        Показывает сводку по введённым данным.
        """
        # !r в f-строке — вставляет repr() (со кавычками), удобно
        # для отладки, чтобы видеть, что именно пришло.
        messagebox.showinfo(
            "Информация",
            f"Имя: {self.name_var.get()!r}\n"
            f"Возраст: {self.age_var.get()}\n"
            f"Цвет: {self.color_var.get()}\n"
            f"Согласие: {self.agree_var.get()}",
        )

    def _on_scale_change(self, value: str) -> None:
        """
        Реакция на изменение ползунка Scale.

        Tkinter передаёт в command значение Scale в виде СТРОКИ
        (даже когда переменная DoubleVar). Поэтому сначала float().
        """
        try:
            # :.0f — округлить до целого и отбросить дробную часть.
            self.scale_label.configure(text=f"{float(value):.0f}")
        except ValueError:
            # На всякий случай: если value не конвертируется (маловероятно).
            pass

    def _run_progress(self) -> None:
        """
        Кнопка «Запустить» — сбрасывает прогресс и запускает анимацию.
        """
        self.progress_var.set(0)
        self._animate_progress()

    def _animate_progress(self) -> None:
        """
        Один шаг анимации прогресс-бара.

        Почему after, а не цикл for/while?
        - Tkinter однопоточный. Если в цикле «занять» главный поток,
          окно перестанет отвечать и «зависнет».
        - root.after(мс, функция) ставит вызов в очередь событий:
          главный цикл (mainloop) обработает его через указанное время.
        - Так окно остаётся отзывчивым даже во время «анимации».
        """
        current = self.progress_var.get()
        if current >= 100:
            self._log("Прогресс завершён")
            return  # достигли максимума — останавливаемся

        self.progress_var.set(current + 5)

        # Запланировать следующий шаг через 50 мс.
        # Возвращаемое значение — id задачи; его можно отменить
        # через root.after_cancel(id), если понадобится.
        self.root.after(50, self._animate_progress)

    def _on_list_double_click(self, event) -> None:
        """
        Двойной клик по Listbox.

        event.widget — виджет, на котором произошло событие
        (мы могли бы написать self.listbox, но event.widget универсальнее).
        """
        widget = event.widget
        # curselection() возвращает кортеж индексов выделенных элементов.
        # В Listbox (без selectmode="multiple") это один индекс.
        selection = widget.curselection()
        if selection:
            # .get(index) — вернуть строку по индексу.
            self._log(f"Listbox: выбран '{widget.get(selection[0])}'")

    def _on_tree_select(self, event) -> None:
        """
        Обработчик выбора строки в Treeview.
        """
        selection = self.tree.selection()  # кортеж id выбранных строк
        if selection:
            # tree.item(id, "values") — вернуть значения ячеек строки
            # как кортеж строк.
            values = self.tree.item(selection[0], "values")
            self._log(f"Treeview: выбрана строка {values}")

    def _on_canvas_click(self, event) -> None:
        """
        Клик по холсту — рисуем красную точку в этом месте.
        """
        r = 4  # радиус точки в пикселях

        # create_oval, вписанный в квадрат (x-r..x+r, y-r..y+r),
        # визуально будет кругом радиуса r.
        self.canvas.create_oval(
            event.x - r, event.y - r, event.x + r, event.y + r,
            fill="red", outline="darkred"
        )
        self._log(f"Клик по холсту: ({event.x}, {event.y})")

    def _on_open(self) -> None:
        """
        Меню Файл → Открыть. Читает первые 200 символов файла
        и показывает их в поле «Заметка».
        """
        # askopenfilename возвращает путь к файлу или "" (пустую строку),
        # если пользователь отменил диалог.
        path = filedialog.askopenfilename(
            title="Открыть файл",
            # filetypes — фильтры в диалоге. Формат: (подпись, маска).
            # "*.*" — «все файлы».
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")],
        )
        if not path:
            return  # отмена

        try:
            # with open(...) — менеджер контекста: файл сам закроется.
            # encoding="utf-8" — важно на Windows, иначе русский
            # текст может читаться с ошибкой.
            with open(path, "r", encoding="utf-8") as f:
                content = f.read(200)  # только первые 200 символов
            self._log(f"Открыт файл: {path}")

            # Очищаем Text. "1.0" — первая строка, нулевой символ;
            # "end" — самый конец (включая завершающий \n).
            self.text.delete("1.0", "end")
            self.text.insert("1.0", content)
        except OSError as exc:
            # OSError — родитель FileNotFoundError, PermissionError и т.д.
            messagebox.showerror("Ошибка", f"Не удалось прочитать файл:\n{exc}")

    def _on_save(self) -> None:
        """
        Меню Файл → Сохранить как. Сохраняет содержимое «Заметки»
        в файл, выбранный пользователем.
        """
        path = filedialog.asksaveasfilename(
            title="Сохранить как",
            # defaultextension подставляется, если пользователь
            # не ввёл расширение.
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt")],
        )
        if not path:
            return

        try:
            # "1.0" — начало, "end-1c" — конец минус один символ
            # (Text всегда добавляет невидимый \n в конец, его
            #  и убираем, чтобы не было лишней пустой строки в файле).
            content = self.text.get("1.0", "end-1c")
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self._log(f"Сохранено: {path}")
        except OSError as exc:
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{exc}")

    def _on_clear_log(self) -> None:
        """
        Меню Правка → Очистить лог.
        """
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")
        self._log("Лог очищен")

    def _on_about(self) -> None:
        """
        Меню Справка → О программе.
        """
        messagebox.showinfo(
            "О программе",
            "Демонстрационное приложение Tkinter.\n"
            "Показывает основные виджеты и приёмы.",
        )

    def _on_close(self) -> None:
        """
        Обработчик закрытия окна (крестик).

        Через root.protocol("WM_DELETE_WINDOW", self._on_close) мы
        перехватили стандартное действие. Теперь спрашиваем
        подтверждение. Если пользователь отвечает «Да» —
        уничтожаем окно через root.destroy().

        Важно: root.destroy() полностью закрывает приложение и
        останавливает mainloop. root.quit() только выходит из mainloop
        (окно может остаться, если запускали в IDLE/Jupyter).
        """
        # askyesno возвращает True (Yes) или False (No).
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.root.destroy()


# =====================================================================
# ТОЧКА ВХОДА
# =====================================================================
def main() -> None:
    """
    Создаёт главное окно, применяет тему ttk, запускает приложение.

    Отдельная функция нужна:
    1. Чтобы код модуля можно было импортировать (например, из тестов)
       и не запускать приложение при импорте — спасает проверка
       `if __name__ == "__main__":`.
    2. Чтобы легко расширять точку входа: логирование, разбор
       аргументов командной строки и т.п.
    """
    # tk.Tk() — создать главное окно. Может быть только одно на
    # процесс одновременно (Tkinter не любит несколько Tk() без
    # Toplevel).
    root = tk.Tk()

    # Смена темы ttk. Разные темы дают разный внешний вид кнопок,
    # полей и т.д. На разных ОС доступные темы разные:
    #   Linux  : clam, alt, default, classic
    #   Windows: vista, winnative, xpnative, clam, alt, ...
    #   macOS  : aqua, clam, alt, default, classic
    # "clam" есть везде и выглядит аккуратно, поэтому берём его.
    # Оборачиваем в try: если темы нет (маловероятно) — не падаем.
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass

    # Создаём приложение (внутри конструктора собирается весь UI).
    DemoApp(root)

    # mainloop() — главный цикл обработки событий. Он:
    #   - ждёт клики, нажатия клавиш, перерисовки;
    #   - вызывает наши обработчики;
    #   - выполняется, пока окно не закроют.
    # БЕЗ mainloop окно не появится (или появится и сразу зависнет).
    root.mainloop()


if __name__ == "__main__":
    # Этот блок выполняется, ТОЛЬКО если файл запущен как скрипт,
    # а не импортирован как модуль. Это стандартная практика.
    main()
