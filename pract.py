import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import Optional, List, Dict, Any

# Импортируем класс MuseumDB из предыдущего кода
# (я добавлю его в этот же файл для полноты)

class MuseumDB:
    def __init__(self, db_name: str = "museum.db"):
        """Инициализация подключения к базе данных"""
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.insert_default_data()
    
    def create_tables(self):
        """Создание всех таблиц базы данных"""
        tables = [
            """
            CREATE TABLE IF NOT EXISTS Roles (
                role_id INTEGER PRIMARY KEY AUTOINCREMENT,
                role_name VARCHAR(50) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(100),
                full_name VARCHAR(255),
                role_id INTEGER NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (role_id) REFERENCES Roles(role_id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS EventTypes (
                type_id INTEGER PRIMARY KEY AUTOINCREMENT,
                type_name VARCHAR(100) NOT NULL,
                description TEXT,
                age_category VARCHAR(50)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Employees (
                employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name VARCHAR(255) NOT NULL,
                position VARCHAR(100),
                date_of_birth DATE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS BookingStatuses (
                status_id INTEGER PRIMARY KEY AUTOINCREMENT,
                status_name VARCHAR(50) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Excursions (
                excursion_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(255) NOT NULL,
                type_id INTEGER NOT NULL,
                employee_id INTEGER,
                date_time TIMESTAMP NOT NULL,
                max_people INTEGER NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                is_active BOOLEAN NOT NULL DEFAULT 1,
                FOREIGN KEY (type_id) REFERENCES EventTypes(type_id),
                FOREIGN KEY (employee_id) REFERENCES Employees(employee_id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Bookings (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                excursion_id INTEGER NOT NULL,
                num_people INTEGER NOT NULL,
                status_id INTEGER NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES Users(user_id),
                FOREIGN KEY (excursion_id) REFERENCES Excursions(excursion_id),
                FOREIGN KEY (status_id) REFERENCES BookingStatuses(status_id)
            )
            """
        ]
        
        for table_sql in tables:
            self.cursor.execute(table_sql)
        self.conn.commit()
    
    def insert_default_data(self):
        """Вставка начальных данных (роли, статусы, типы мероприятий)"""
        # Проверяем, есть ли уже данные
        self.cursor.execute("SELECT COUNT(*) FROM Roles")
        if self.cursor.fetchone()[0] == 0:
            # Роли
            roles = [
                ('Посетитель',),
                ('Менеджер',),
                ('Админ',)
            ]
            self.cursor.executemany("INSERT INTO Roles (role_name) VALUES (?)", roles)
            
            # Статусы бронирований
            statuses = [
                ('Новая',),
                ('Подтверждена',),
                ('Оплачена',),
                ('Отменена',)
            ]
            self.cursor.executemany("INSERT INTO BookingStatuses (status_name) VALUES (?)", statuses)
            
            # Типы мероприятий
            event_types = [
                ('Экскурсия', 'Обзорные и тематические экскурсии', '12+'),
                ('Мастер-класс', 'Практические занятия', '6+'),
                ('Лекция', 'Научно-популярные лекции', '16+')
            ]
            self.cursor.executemany(
                "INSERT INTO EventTypes (type_name, description, age_category) VALUES (?, ?, ?)", 
                event_types
            )
            
            # Тестовый сотрудник
            self.cursor.execute(
                "INSERT INTO Employees (full_name, position) VALUES (?, ?)",
                ('Иванов Иван Иванович', 'Старший научный сотрудник')
            )
            
            # Тестовый пользователь
            self.cursor.execute(
                "INSERT INTO Users (username, full_name, role_id) VALUES (?, ?, ?)",
                ('test_user', 'Тестовый Пользователь', 1)
            )
            
            self.conn.commit()
    
    # ========== CRUD методы ==========
    
    # Users
    def create_user(self, username: str, full_name: str, role_id: int) -> int:
        self.cursor.execute(
            "INSERT INTO Users (username, full_name, role_id) VALUES (?, ?, ?)",
            (username, full_name, role_id)
        )
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_all_users(self) -> List[Dict]:
        self.cursor.execute("""
            SELECT u.*, r.role_name 
            FROM Users u 
            LEFT JOIN Roles r ON u.role_id = r.role_id 
            ORDER BY u.user_id
        """)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def delete_user(self, user_id: int) -> bool:
        self.cursor.execute("DELETE FROM Users WHERE user_id = ?", (user_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    # Employees
    def create_employee(self, full_name: str, position: str = None, date_of_birth: str = None) -> int:
        self.cursor.execute(
            "INSERT INTO Employees (full_name, position, date_of_birth) VALUES (?, ?, ?)",
            (full_name, position, date_of_birth)
        )
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_all_employees(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM Employees ORDER BY employee_id")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def delete_employee(self, employee_id: int) -> bool:
        self.cursor.execute("DELETE FROM Employees WHERE employee_id = ?", (employee_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    # EventTypes
    def create_event_type(self, type_name: str, description: str = None, age_category: str = None) -> int:
        self.cursor.execute(
            "INSERT INTO EventTypes (type_name, description, age_category) VALUES (?, ?, ?)",
            (type_name, description, age_category)
        )
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_all_event_types(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM EventTypes ORDER BY type_id")
        return [dict(row) for row in self.cursor.fetchall()]
    
    # Excursions
    def create_excursion(self, title: str, type_id: int, employee_id: int = None, 
                        date_time: str = None, max_people: int = 20, 
                        price: float = 0.0, is_active: bool = True) -> int:
        if date_time is None:
            date_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        self.cursor.execute(
            """INSERT INTO Excursions 
            (title, type_id, employee_id, date_time, max_people, price, is_active) 
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (title, type_id, employee_id, date_time, max_people, price, is_active)
        )
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_all_excursions(self) -> List[Dict]:
        self.cursor.execute("""
            SELECT e.*, et.type_name, emp.full_name as employee_name
            FROM Excursions e
            LEFT JOIN EventTypes et ON e.type_id = et.type_id
            LEFT JOIN Employees emp ON e.employee_id = emp.employee_id
            ORDER BY e.date_time
        """)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def delete_excursion(self, excursion_id: int) -> bool:
        self.cursor.execute("DELETE FROM Excursions WHERE excursion_id = ?", (excursion_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    # Bookings
    def create_booking(self, user_id: int, excursion_id: int, num_people: int, status_id: int = 1) -> int:
        self.cursor.execute(
            """INSERT INTO Bookings 
            (user_id, excursion_id, num_people, status_id) 
            VALUES (?, ?, ?, ?)""",
            (user_id, excursion_id, num_people, status_id)
        )
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_all_bookings(self) -> List[Dict]:
        self.cursor.execute("""
            SELECT b.*, 
                   u.full_name as user_name,
                   e.title as excursion_title,
                   s.status_name
            FROM Bookings b
            LEFT JOIN Users u ON b.user_id = u.user_id
            LEFT JOIN Excursions e ON b.excursion_id = e.excursion_id
            LEFT JOIN BookingStatuses s ON b.status_id = s.status_id
            ORDER BY b.created_at DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def delete_booking(self, booking_id: int) -> bool:
        self.cursor.execute("DELETE FROM Bookings WHERE booking_id = ?", (booking_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    # Вспомогательные методы для получения справочников
    def get_all_roles(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM Roles ORDER BY role_id")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_booking_statuses(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM BookingStatuses ORDER BY status_id")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def close(self):
        """Закрытие соединения с базой данных"""
        self.conn.close()


# ========== GUI Application ==========

class MuseumApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Музейная система управления")
        self.root.geometry("1200x700")
        
        # Инициализация базы данных
        self.db = MuseumDB()
        
        # Создание виджетов
        self.create_widgets()
        
        # Загрузка начальных данных
        self.refresh_all_tables()
    
    def create_widgets(self):
        # Создаем Notebook для вкладок
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Создаем вкладки
        self.create_users_tab()
        self.create_employees_tab()
        self.create_excursions_tab()
        self.create_bookings_tab()
        self.create_event_types_tab()
        
        # Кнопка обновления всех данных
        refresh_btn = tk.Button(self.root, text="Обновить все данные", 
                               command=self.refresh_all_tables,
                               bg="lightblue", font=("Arial", 10))
        refresh_btn.pack(pady=5)
    
    def create_users_tab(self):
        # Вкладка пользователей
        users_tab = ttk.Frame(self.notebook)
        self.notebook.add(users_tab, text="Пользователи")
        
        # Фрейм для формы добавления
        form_frame = ttk.LabelFrame(users_tab, text="Добавить нового пользователя", padding=10)
        form_frame.pack(fill='x', padx=5, pady=5)
        
        # Поля формы
        tk.Label(form_frame, text="Имя пользователя:").grid(row=0, column=0, sticky='w', pady=2)
        self.username_entry = tk.Entry(form_frame, width=30)
        self.username_entry.grid(row=0, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Полное имя:").grid(row=1, column=0, sticky='w', pady=2)
        self.fullname_entry = tk.Entry(form_frame, width=30)
        self.fullname_entry.grid(row=1, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Роль:").grid(row=2, column=0, sticky='w', pady=2)
        self.role_combobox = ttk.Combobox(form_frame, width=27)
        self.role_combobox.grid(row=2, column=1, pady=2, padx=5)
        
        # Кнопка добавления
        add_btn = tk.Button(form_frame, text="Добавить пользователя", 
                           command=self.add_user, bg="lightgreen")
        add_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Таблица пользователей
        table_frame = ttk.LabelFrame(users_tab, text="Список пользователей", padding=10)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Создаем Treeview
        self.users_tree = ttk.Treeview(table_frame, columns=('ID', 'Имя пользователя', 'Полное имя', 'Роль'), 
                                       show='headings', height=15)
        
        # Настраиваем колонки
        self.users_tree.heading('ID', text='ID')
        self.users_tree.heading('Имя пользователя', text='Имя пользователя')
        self.users_tree.heading('Полное имя', text='Полное имя')
        self.users_tree.heading('Роль', text='Роль')
        
        self.users_tree.column('ID', width=50)
        self.users_tree.column('Имя пользователя', width=150)
        self.users_tree.column('Полное имя', width=200)
        self.users_tree.column('Роль', width=100)
        
        # Добавляем scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещаем виджеты
        self.users_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Кнопка удаления
        delete_btn = tk.Button(table_frame, text="Удалить выбранного", 
                              command=self.delete_user, bg="lightcoral")
        delete_btn.pack(pady=5)
    
    def create_employees_tab(self):
        # Вкладка сотрудников
        employees_tab = ttk.Frame(self.notebook)
        self.notebook.add(employees_tab, text="Сотрудники")
        
        # Фрейм для формы добавления
        form_frame = ttk.LabelFrame(employees_tab, text="Добавить нового сотрудника", padding=10)
        form_frame.pack(fill='x', padx=5, pady=5)
        
        # Поля формы
        tk.Label(form_frame, text="Полное имя:").grid(row=0, column=0, sticky='w', pady=2)
        self.emp_name_entry = tk.Entry(form_frame, width=30)
        self.emp_name_entry.grid(row=0, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Должность:").grid(row=1, column=0, sticky='w', pady=2)
        self.position_entry = tk.Entry(form_frame, width=30)
        self.position_entry.grid(row=1, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Дата рождения (ГГГГ-ММ-ДД):").grid(row=2, column=0, sticky='w', pady=2)
        self.birthdate_entry = tk.Entry(form_frame, width=30)
        self.birthdate_entry.grid(row=2, column=1, pady=2, padx=5)
        
        # Кнопка добавления
        add_btn = tk.Button(form_frame, text="Добавить сотрудника", 
                           command=self.add_employee, bg="lightgreen")
        add_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Таблица сотрудников
        table_frame = ttk.LabelFrame(employees_tab, text="Список сотрудников", padding=10)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Создаем Treeview
        self.employees_tree = ttk.Treeview(table_frame, columns=('ID', 'ФИО', 'Должность', 'Дата рождения'), 
                                          show='headings', height=15)
        
        # Настраиваем колонки
        self.employees_tree.heading('ID', text='ID')
        self.employees_tree.heading('ФИО', text='ФИО')
        self.employees_tree.heading('Должность', text='Должность')
        self.employees_tree.heading('Дата рождения', text='Дата рождения')
        
        self.employees_tree.column('ID', width=50)
        self.employees_tree.column('ФИО', width=200)
        self.employees_tree.column('Должность', width=150)
        self.employees_tree.column('Дата рождения', width=100)
        
        # Добавляем scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.employees_tree.yview)
        self.employees_tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещаем виджеты
        self.employees_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Кнопка удаления
        delete_btn = tk.Button(table_frame, text="Удалить выбранного", 
                              command=self.delete_employee, bg="lightcoral")
        delete_btn.pack(pady=5)
    
    def create_excursions_tab(self):
        # Вкладка мероприятий
        excursions_tab = ttk.Frame(self.notebook)
        self.notebook.add(excursions_tab, text="Мероприятия")
        
        # Фрейм для формы добавления
        form_frame = ttk.LabelFrame(excursions_tab, text="Добавить новое мероприятие", padding=10)
        form_frame.pack(fill='x', padx=5, pady=5)
        
        # Поля формы
        tk.Label(form_frame, text="Название:").grid(row=0, column=0, sticky='w', pady=2)
        self.exc_title_entry = tk.Entry(form_frame, width=30)
        self.exc_title_entry.grid(row=0, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Тип мероприятия:").grid(row=1, column=0, sticky='w', pady=2)
        self.exc_type_combobox = ttk.Combobox(form_frame, width=27)
        self.exc_type_combobox.grid(row=1, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Сотрудник:").grid(row=2, column=0, sticky='w', pady=2)
        self.exc_employee_combobox = ttk.Combobox(form_frame, width=27)
        self.exc_employee_combobox.grid(row=2, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Дата и время (ГГГГ-ММ-ДД ЧЧ:ММ):").grid(row=3, column=0, sticky='w', pady=2)
        self.exc_datetime_entry = tk.Entry(form_frame, width=30)
        self.exc_datetime_entry.insert(0, datetime.now().strftime('%Y-%m-%d %H:%M'))
        self.exc_datetime_entry.grid(row=3, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Макс. участников:").grid(row=4, column=0, sticky='w', pady=2)
        self.exc_maxpeople_entry = tk.Entry(form_frame, width=30)
        self.exc_maxpeople_entry.insert(0, "20")
        self.exc_maxpeople_entry.grid(row=4, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Цена:").grid(row=5, column=0, sticky='w', pady=2)
        self.exc_price_entry = tk.Entry(form_frame, width=30)
        self.exc_price_entry.insert(0, "0.00")
        self.exc_price_entry.grid(row=5, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Активно:").grid(row=6, column=0, sticky='w', pady=2)
        self.exc_active_var = tk.BooleanVar(value=True)
        self.exc_active_check = tk.Checkbutton(form_frame, variable=self.exc_active_var)
        self.exc_active_check.grid(row=6, column=1, sticky='w', pady=2, padx=5)
        
        # Кнопка добавления
        add_btn = tk.Button(form_frame, text="Добавить мероприятие", 
                           command=self.add_excursion, bg="lightgreen")
        add_btn.grid(row=7, column=0, columnspan=2, pady=10)
        
        # Таблица мероприятий
        table_frame = ttk.LabelFrame(excursions_tab, text="Список мероприятий", padding=10)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Создаем Treeview
        self.excursions_tree = ttk.Treeview(table_frame, 
                                          columns=('ID', 'Название', 'Тип', 'Дата', 'Макс. чел.', 'Цена', 'Статус'), 
                                          show='headings', height=15)
        
        # Настраиваем колонки
        self.excursions_tree.heading('ID', text='ID')
        self.excursions_tree.heading('Название', text='Название')
        self.excursions_tree.heading('Тип', text='Тип')
        self.excursions_tree.heading('Дата', text='Дата')
        self.excursions_tree.heading('Макс. чел.', text='Макс. чел.')
        self.excursions_tree.heading('Цена', text='Цена')
        self.excursions_tree.heading('Статус', text='Статус')
        
        self.excursions_tree.column('ID', width=50)
        self.excursions_tree.column('Название', width=200)
        self.excursions_tree.column('Тип', width=100)
        self.excursions_tree.column('Дата', width=150)
        self.excursions_tree.column('Макс. чел.', width=80)
        self.excursions_tree.column('Цена', width=80)
        self.excursions_tree.column('Статус', width=80)
        
        # Добавляем scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.excursions_tree.yview)
        self.excursions_tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещаем виджеты
        self.excursions_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Кнопка удаления
        delete_btn = tk.Button(table_frame, text="Удалить выбранное", 
                              command=self.delete_excursion, bg="lightcoral")
        delete_btn.pack(pady=5)
    
    def create_bookings_tab(self):
        # Вкладка бронирований
        bookings_tab = ttk.Frame(self.notebook)
        self.notebook.add(bookings_tab, text="Бронирования")
        
        # Фрейм для формы добавления
        form_frame = ttk.LabelFrame(bookings_tab, text="Создать новое бронирование", padding=10)
        form_frame.pack(fill='x', padx=5, pady=5)
        
        # Поля формы
        tk.Label(form_frame, text="Пользователь:").grid(row=0, column=0, sticky='w', pady=2)
        self.booking_user_combobox = ttk.Combobox(form_frame, width=27)
        self.booking_user_combobox.grid(row=0, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Мероприятие:").grid(row=1, column=0, sticky='w', pady=2)
        self.booking_excursion_combobox = ttk.Combobox(form_frame, width=27)
        self.booking_excursion_combobox.grid(row=1, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Количество человек:").grid(row=2, column=0, sticky='w', pady=2)
        self.booking_numpeople_entry = tk.Entry(form_frame, width=30)
        self.booking_numpeople_entry.insert(0, "1")
        self.booking_numpeople_entry.grid(row=2, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Статус:").grid(row=3, column=0, sticky='w', pady=2)
        self.booking_status_combobox = ttk.Combobox(form_frame, width=27)
        self.booking_status_combobox.grid(row=3, column=1, pady=2, padx=5)
        
        # Кнопка добавления
        add_btn = tk.Button(form_frame, text="Создать бронирование", 
                           command=self.add_booking, bg="lightgreen")
        add_btn.grid(row=4, column=0, columnspan=2, pady=10)
        
        # Таблица бронирований
        table_frame = ttk.LabelFrame(bookings_tab, text="Список бронирований", padding=10)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Создаем Treeview
        self.bookings_tree = ttk.Treeview(table_frame, 
                                         columns=('ID', 'Пользователь', 'Мероприятие', 'Кол-во', 'Статус', 'Дата создания'), 
                                         show='headings', height=15)
        
        # Настраиваем колонки
        self.bookings_tree.heading('ID', text='ID')
        self.bookings_tree.heading('Пользователь', text='Пользователь')
        self.bookings_tree.heading('Мероприятие', text='Мероприятие')
        self.bookings_tree.heading('Кол-во', text='Кол-во')
        self.bookings_tree.heading('Статус', text='Статус')
        self.bookings_tree.heading('Дата создания', text='Дата создания')
        
        self.bookings_tree.column('ID', width=50)
        self.bookings_tree.column('Пользователь', width=150)
        self.bookings_tree.column('Мероприятие', width=200)
        self.bookings_tree.column('Кол-во', width=80)
        self.bookings_tree.column('Статус', width=100)
        self.bookings_tree.column('Дата создания', width=150)
        
        # Добавляем scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.bookings_tree.yview)
        self.bookings_tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещаем виджеты
        self.bookings_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Кнопка удаления
        delete_btn = tk.Button(table_frame, text="Удалить выбранное", 
                              command=self.delete_booking, bg="lightcoral")
        delete_btn.pack(pady=5)
    
    def create_event_types_tab(self):
        # Вкладка типов мероприятий
        types_tab = ttk.Frame(self.notebook)
        self.notebook.add(types_tab, text="Типы мероприятий")
        
        # Фрейм для формы добавления
        form_frame = ttk.LabelFrame(types_tab, text="Добавить новый тип мероприятия", padding=10)
        form_frame.pack(fill='x', padx=5, pady=5)
        
        # Поля формы
        tk.Label(form_frame, text="Название типа:").grid(row=0, column=0, sticky='w', pady=2)
        self.type_name_entry = tk.Entry(form_frame, width=30)
        self.type_name_entry.grid(row=0, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Описание:").grid(row=1, column=0, sticky='w', pady=2)
        self.type_desc_entry = tk.Entry(form_frame, width=30)
        self.type_desc_entry.grid(row=1, column=1, pady=2, padx=5)
        
        tk.Label(form_frame, text="Возрастная категория:").grid(row=2, column=0, sticky='w', pady=2)
        self.type_age_entry = tk.Entry(form_frame, width=30)
        self.type_age_entry.grid(row=2, column=1, pady=2, padx=5)
        
        # Кнопка добавления
        add_btn = tk.Button(form_frame, text="Добавить тип", 
                           command=self.add_event_type, bg="lightgreen")
        add_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Таблица типов мероприятий
        table_frame = ttk.LabelFrame(types_tab, text="Список типов мероприятий", padding=10)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Создаем Treeview
        self.types_tree = ttk.Treeview(table_frame, columns=('ID', 'Название', 'Описание', 'Возраст'), 
                                       show='headings', height=15)
        
        # Настраиваем колонки
        self.types_tree.heading('ID', text='ID')
        self.types_tree.heading('Название', text='Название')
        self.types_tree.heading('Описание', text='Описание')
        self.types_tree.heading('Возраст', text='Возраст')
        
        self.types_tree.column('ID', width=50)
        self.types_tree.column('Название', width=150)
        self.types_tree.column('Описание', width=250)
        self.types_tree.column('Возраст', width=100)
        
        # Добавляем scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.types_tree.yview)
        self.types_tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещаем виджеты
        self.types_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Кнопка удаления
        delete_btn = tk.Button(table_frame, text="Удалить выбранный", 
                              command=self.delete_event_type, bg="lightcoral")
        delete_btn.pack(pady=5)
    
    # ========== Методы для работы с данными ==========
    
    def refresh_all_tables(self):
        """Обновление всех таблиц и комбобоксов"""
        try:
            # Обновление комбобоксов
            roles = self.db.get_all_roles()
            self.role_combobox['values'] = [f"{r['role_id']}: {r['role_name']}" for r in roles]
            if roles:
                self.role_combobox.current(0)
            
            event_types = self.db.get_all_event_types()
            self.exc_type_combobox['values'] = [f"{t['type_id']}: {t['type_name']}" for t in event_types]
            if event_types:
                self.exc_type_combobox.current(0)
            
            employees = self.db.get_all_employees()
            self.exc_employee_combobox['values'] = [f"{e['employee_id']}: {e['full_name']}" for e in employees]
            if employees:
                self.exc_employee_combobox.current(0)
            
            users = self.db.get_all_users()
            self.booking_user_combobox['values'] = [f"{u['user_id']}: {u['full_name']}" for u in users]
            if users:
                self.booking_user_combobox.current(0)
            
            excursions = self.db.get_all_excursions()
            self.booking_excursion_combobox['values'] = [f"{e['excursion_id']}: {e['title']}" for e in excursions]
            if excursions:
                self.booking_excursion_combobox.current(0)
            
            statuses = self.db.get_booking_statuses()
            self.booking_status_combobox['values'] = [f"{s['status_id']}: {s['status_name']}" for s in statuses]
            if statuses:
                self.booking_status_combobox.current(0)
            
            # Обновление таблиц
            self.refresh_users_table()
            self.refresh_employees_table()
            self.refresh_excursions_table()
            self.refresh_bookings_table()
            self.refresh_types_table()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при обновлении данных: {str(e)}")
    
    def refresh_users_table(self):
        """Обновление таблицы пользователей"""
        # Очищаем таблицу
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        # Заполняем новыми данными
        users = self.db.get_all_users()
        for user in users:
            self.users_tree.insert('', 'end', values=(
                user['user_id'],
                user['username'],
                user['full_name'],
                user['role_name']
            ))
    
    def refresh_employees_table(self):
        """Обновление таблицы сотрудников"""
        for item in self.employees_tree.get_children():
            self.employees_tree.delete(item)
        
        employees = self.db.get_all_employees()
        for emp in employees:
            self.employees_tree.insert('', 'end', values=(
                emp['employee_id'],
                emp['full_name'],
                emp['position'],
                emp['date_of_birth']
            ))
    
    def refresh_excursions_table(self):
        """Обновление таблицы мероприятий"""
        for item in self.excursions_tree.get_children():
            self.excursions_tree.delete(item)
        
        excursions = self.db.get_all_excursions()
        for exc in excursions:
            status = "Активно" if exc['is_active'] else "Неактивно"
            self.excursions_tree.insert('', 'end', values=(
                exc['excursion_id'],
                exc['title'],
                exc['type_name'],
                exc['date_time'],
                exc['max_people'],
                exc['price'],
                status
            ))
    
    def refresh_bookings_table(self):
        """Обновление таблицы бронирований"""
        for item in self.bookings_tree.get_children():
            self.bookings_tree.delete(item)
        
        bookings = self.db.get_all_bookings()
        for book in bookings:
            self.bookings_tree.insert('', 'end', values=(
                book['booking_id'],
                book['user_name'],
                book['excursion_title'],
                book['num_people'],
                book['status_name'],
                book['created_at']
            ))
    
    def refresh_types_table(self):
        """Обновление таблицы типов мероприятий"""
        for item in self.types_tree.get_children():
            self.types_tree.delete(item)
        
        types = self.db.get_all_event_types()
        for t in types:
            self.types_tree.insert('', 'end', values=(
                t['type_id'],
                t['type_name'],
                t['description'],
                t['age_category']
            ))
    
    # ========== Методы добавления записей ==========
    
    def add_user(self):
        """Добавление нового пользователя"""
        username = self.username_entry.get().strip()
        fullname = self.fullname_entry.get().strip()
        role_str = self.role_combobox.get()
        
        if not username or not fullname or not role_str:
            messagebox.showwarning("Внимание", "Заполните все поля!")
            return
        
        try:
            role_id = int(role_str.split(':')[0])
            user_id = self.db.create_user(username, fullname, role_id)
            messagebox.showinfo("Успех", f"Пользователь добавлен с ID: {user_id}")
            
            # Очищаем поля
            self.username_entry.delete(0, tk.END)
            self.fullname_entry.delete(0, tk.END)
            
            # Обновляем таблицу
            self.refresh_users_table()
            self.refresh_all_tables()  # Обновляем комбобоксы
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при добавлении пользователя: {str(e)}")
    
    def add_employee(self):
        """Добавление нового сотрудника"""
        fullname = self.emp_name_entry.get().strip()
        position = self.position_entry.get().strip()
        birthdate = self.birthdate_entry.get().strip()
        
        if not fullname:
            messagebox.showwarning("Внимание", "Введите полное имя!")
            return
        
        try:
            employee_id = self.db.create_employee(fullname, position if position else None, 
                                                 birthdate if birthdate else None)
            messagebox.showinfo("Успех", f"Сотрудник добавлен с ID: {employee_id}")
            
            # Очищаем поля
            self.emp_name_entry.delete(0, tk.END)
            self.position_entry.delete(0, tk.END)
            self.birthdate_entry.delete(0, tk.END)
            
            # Обновляем таблицу
            self.refresh_employees_table()
            self.refresh_all_tables()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при добавлении сотрудника: {str(e)}")
    
    def add_excursion(self):
        """Добавление нового мероприятия"""
        title = self.exc_title_entry.get().strip()
        type_str = self.exc_type_combobox.get()
        employee_str = self.exc_employee_combobox.get()
        datetime_str = self.exc_datetime_entry.get().strip()
        max_people = self.exc_maxpeople_entry.get().strip()
        price = self.exc_price_entry.get().strip()
        is_active = self.exc_active_var.get()
        
        if not title or not type_str or not datetime_str or not max_people or not price:
            messagebox.showwarning("Внимание", "Заполните все обязательные поля!")
            return
        
        try:
            type_id = int(type_str.split(':')[0])
            employee_id = int(employee_str.split(':')[0]) if employee_str else None
            max_people_int = int(max_people)
            price_float = float(price)
            
            excursion_id = self.db.create_excursion(
                title=title,
                type_id=type_id,
                employee_id=employee_id,
                date_time=datetime_str,
                max_people=max_people_int,
                price=price_float,
                is_active=is_active
            )
            
            messagebox.showinfo("Успех", f"Мероприятие добавлено с ID: {excursion_id}")
            
            # Очищаем поля
            self.exc_title_entry.delete(0, tk.END)
            self.exc_datetime_entry.delete(0, tk.END)
            self.exc_maxpeople_entry.delete(0, tk.END)
            self.exc_price_entry.delete(0, tk.END)
            self.exc_datetime_entry.insert(0, datetime.now().strftime('%Y-%m-%d %H:%M'))
            self.exc_maxpeople_entry.insert(0, "20")
            self.exc_price_entry.insert(0, "0.00")
            
            # Обновляем таблицу
            self.refresh_excursions_table()
            self.refresh_all_tables()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте правильность числовых полей!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при добавлении мероприятия: {str(e)}")
    
    def add_booking(self):
        """Добавление нового бронирования"""
        user_str = self.booking_user_combobox.get()
        excursion_str = self.booking_excursion_combobox.get()
        num_people = self.booking_numpeople_entry.get().strip()
        status_str = self.booking_status_combobox.get()
        
        if not user_str or not excursion_str or not num_people or not status_str:
            messagebox.showwarning("Внимание", "Заполните все поля!")
            return
        
        try:
            user_id = int(user_str.split(':')[0])
            excursion_id = int(excursion_str.split(':')[0])
            num_people_int = int(num_people)
            status_id = int(status_str.split(':')[0])
            
            booking_id = self.db.create_booking(
                user_id=user_id,
                excursion_id=excursion_id,
                num_people=num_people_int,
                status_id=status_id
            )
            
            messagebox.showinfo("Успех", f"Бронирование создано с ID: {booking_id}")
            
            # Очищаем поля
            self.booking_numpeople_entry.delete(0, tk.END)
            self.booking_numpeople_entry.insert(0, "1")
            
            # Обновляем таблицу
            self.refresh_bookings_table()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте правильность числовых полей!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при создании бронирования: {str(e)}")
    
    def add_event_type(self):
        """Добавление нового типа мероприятия"""
        type_name = self.type_name_entry.get().strip()
        description = self.type_desc_entry.get().strip()
        age_category = self.type_age_entry.get().strip()
        
        if not type_name:
            messagebox.showwarning("Внимание", "Введите название типа!")
            return
        
        try:
            type_id = self.db.create_event_type(type_name, description if description else None, 
                                               age_category if age_category else None)
            messagebox.showinfo("Успех", f"Тип мероприятия добавлен с ID: {type_id}")
            
            # Очищаем поля
            self.type_name_entry.delete(0, tk.END)
            self.type_desc_entry.delete(0, tk.END)
            self.type_age_entry.delete(0, tk.END)
            
            # Обновляем таблицу
            self.refresh_types_table()
            self.refresh_all_tables()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при добавлении типа мероприятия: {str(e)}")
    
    # ========== Методы удаления записей ==========
    
    def delete_user(self):
        """Удаление пользователя"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя для удаления!")
            return
        
        item = self.users_tree.item(selected[0])
        user_id = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить пользователя {item['values'][2]}?"):
            try:
                if self.db.delete_user(user_id):
                    messagebox.showinfo("Успех", "Пользователь удален!")
                    self.refresh_users_table()
                    self.refresh_all_tables()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить пользователя")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")
    
    def delete_employee(self):
        """Удаление сотрудника"""
        selected = self.employees_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите сотрудника для удаления!")
            return
        
        item = self.employees_tree.item(selected[0])
        employee_id = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить сотрудника {item['values'][1]}?"):
            try:
                if self.db.delete_employee(employee_id):
                    messagebox.showinfo("Успех", "Сотрудник удален!")
                    self.refresh_employees_table()
                    self.refresh_all_tables()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить сотрудника")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")
    
    def delete_excursion(self):
        """Удаление мероприятия"""
        selected = self.excursions_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите мероприятие для удаления!")
            return
        
        item = self.excursions_tree.item(selected[0])
        excursion_id = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить мероприятие '{item['values'][1]}'?"):
            try:
                if self.db.delete_excursion(excursion_id):
                    messagebox.showinfo("Успех", "Мероприятие удалено!")
                    self.refresh_excursions_table()
                    self.refresh_all_tables()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить мероприятие")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")
    
    def delete_booking(self):
        """Удаление бронирования"""
        selected = self.bookings_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите бронирование для удаления!")
            return
        
        item = self.bookings_tree.item(selected[0])
        booking_id = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить бронирование ID: {booking_id}?"):
            try:
                if self.db.delete_booking(booking_id):
                    messagebox.showinfo("Успех", "Бронирование удалено!")
                    self.refresh_bookings_table()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить бронирование")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")
    
    def delete_event_type(self):
        """Удаление типа мероприятия"""
        selected = self.types_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите тип для удаления!")
            return
        
        item = self.types_tree.item(selected[0])
        type_id = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить тип мероприятия '{item['values'][1]}'?"):
            try:
                if self.db.delete_event_type(type_id):
                    messagebox.showinfo("Успех", "Тип мероприятия удален!")
                    self.refresh_types_table()
                    self.refresh_all_tables()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить тип мероприятия")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")
    
    def __del__(self):
        """Закрытие соединения при удалении объекта"""
        if hasattr(self, 'db'):
            self.db.close()


def main():
    root = tk.Tk()
    app = MuseumApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()