import tkinter as tk
from tkinter import ttk, messagebox
import json
import datetime

# --- Настройки приложения ---
FILE_NAME = "weather.json"

# Цветовая палитра для интерфейса
COLORS = {
    'bg_main': '#f0f8ff',      # Лёгкий голубой фон
    'bg_frame': '#e6f3ff',     # Более тёмный голубой для рамок
    'btn_primary': '#4682b4',  # Синий для основных кнопок
    'btn_secondary': '#87ceeb', # Голубой для второстепенных кнопок
    'text_dark': '#2f4f4f',   # Тёмно‑серый для основного текста
    'text_light': '#f8f8ff'    # Почти белый для текста на кнопках
}

# --- Глобальные данные ---
records = []  # Список для хранения записей о погоде

# --- Функции работы с данными ---

def load_data():
    """Загружает данные о погоде из JSON‑файла.
    Возвращает пустой список при ошибке чтения.
    """
    try:
        with open(FILE_NAME, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_data():
    """Сохраняет текущие записи в JSON‑файл с форматированием.
    Обеспечивает читаемость файла за счёт отступов и корректной кодировки.
    """
    with open(FILE_NAME, 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=4)

def add_record():
    """Обрабатывает добавление новой записи о погоде.
    Выполняет валидацию данных и обновляет интерфейс.
    """
    # 1. Получаем данные из полей ввода
    date = date_entry.get().strip()
    temp = temp_entry.get().strip()
    desc = desc_entry.get().strip()
    rain = "Да" if rain_var.get() else "Нет"

    # 2. Проверяем корректность ввода
    if not date or not temp or not desc:
        messagebox.showerror("Ошибка ввода", "Все обязательные поля должны быть заполнены!")
        return

    try:
        float(temp)  # Проверяем, что температура — число
    except ValueError:
        messagebox.showerror("Ошибка ввода", "Температура должна быть числом!")
        return

    # 3. Создаём запись и добавляем в список
    record = {"date": date, "temp": temp, "desc": desc, "rain": rain}
    records.append(record)
    save_data()  # Сохраняем в файл

    # 4. Очищаем поля ввода для следующего использования
    date_entry.delete(0, tk.END)
    temp_entry.delete(0, tk.END)
    desc_entry.delete(0, tk.END)
    rain_var.set(False)

    # 5. Добавляем запись в таблицу интерфейса
    tree.insert("", tk.END, values=(date, temp, desc, rain))
    messagebox.showinfo("Успех", "Запись успешно добавлена!")

def apply_filter():
    """Применяет фильтры по дате и температуре к отображаемым записям.
    Обновляет таблицу согласно заданным критериям.
    """
    filter_date = filter_date_entry.get().strip()
    filter_temp = filter_temp_entry.get().strip()

    # Очищаем таблицу перед новым заполнением
    for i in tree.get_children():
        tree.delete(i)

    # Проходим по записям и выводим подходящие под фильтр
    for rec in records:
        show = True

        # Фильтрация по дате (точное совпадение)
        if filter_date and rec["date"] != filter_date:
            show = False

        # Фильтрация по температуре (выше указанного значения)
        if filter_temp:
            try:
                if float(rec["temp"]) <= float(filter_temp):
                    show = False
            except ValueError:
                pass  # Игнорируем некорректные значения температуры

        if show:
            tree.insert("", tk.END, values=(rec["date"], rec["temp"], rec["desc"], rec["rain"]))

def reset_filter():
    """Сбрасывает все фильтры и отображает полный список записей.
    Очищает поля фильтрации и обновляет таблицу.
    """
    filter_date_entry.delete(0, tk.END)
    filter_temp_entry.delete(0, tk.END)

    # Очищаем таблицу
    for i in tree.get_children():
        tree.delete(i)

    # Заполняем таблицу всеми записями
    for rec in records:
        tree.insert("", tk.END, values=(rec["date"], rec["temp"], rec["desc"], rec["rain"]))

# --- Настройка главного окна ---
root = tk.Tk()
root.title("Дневник погоды")
root.geometry("800x500")
root.configure(bg=COLORS['bg_main'])  # Устанавливаем основной цвет фона

# Загружаем данные при старте приложения
records = load_data()

# --- РАМКА 1: Ввод новой записи ---
input_frame = ttk.LabelFrame(root, text="Новая запись", padding=(15, 10), style='Custom.TLabelframe')
input_frame.pack(pady=15, padx=15, fill="x")

# Стиль для LabelFrame
style = ttk.Style()
style.configure('Custom.TLabelframe', background=COLORS['bg_frame'])
style.configure('Custom.TLabel', background=COLORS['bg_frame'], foreground=COLORS['text_dark'])
style.configure('Custom.TEntry', fieldbackground='white')
style.configure('Primary.TButton', background=COLORS['btn_primary'], foreground=COLORS['text_light'])
style.configure('Secondary.TButton', background=COLORS['btn_secondary'], foreground=COLORS['text_dark'])

# Метки и поля ввода
ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):", style='Custom.TLabel').grid(row=0, column=0, sticky="e", padx=(5, 10), pady=5)
date_entry = ttk.Entry(input_frame, width=20, style='Custom.TEntry')
date_entry.grid(row=0, column=1, sticky="w", padx=5, pady=5)

ttk.Label(input_frame, text="Температура (°C):", style='Custom.TLabel').grid(row=1, column=0, sticky="e", padx=(5, 10), pady=5)
temp_entry = ttk.Entry(input_frame, width=20, style='Custom.TEntry')
temp_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

ttk.Label(input_frame, text="Описание:", style='Custom.TLabel').grid(row=2, column=0, sticky="e", padx=(5, 10), pady=5)
desc_entry = ttk.Entry(input_frame, width=40, style='Custom.TEntry')
desc_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

ttk.Label(input_frame, text="Осадки:", style='Custom.TLabel').grid(row=3, column=0, sticky="e", padx=(5, 10), pady=5)
rain_var = tk.BooleanVar()
ttk.Checkbutton(input_frame, text="Да", variable=rain_var, style='Custom.TCheckbutton').grid(row=3, column=1, sticky="w", padx=5, pady=5)

# Кнопка добавления записи
ttk.Button(input_frame, text="Добавить запись", command=add_record, style='Primary.TButton').grid(
    row=4, column=0, columnspan=2, pady=12, ipadx=20)

# --- РАМКА 2: Фильтрация ---
filter_frame = ttk.LabelFrame(root, text="Фильтр", padding=(15, 10), style='Custom.TLabelframe')
filter_frame.pack(pady=(0, 15), padx=15, fill="x")


ttk.Label(filter_frame, text="Дата:").grid(row=0, column=0, sticky="e", padx=5)
filter_date_entry = ttk.Entry(filter_frame)
filter_date_entry.grid(row=0, column=1, sticky="w", padx=5)

ttk.Label(filter_frame, text="Температура выше:").grid(row=1, column=0, sticky="e", padx=5)
filter_temp_entry = ttk.Entry(filter_frame)
filter_temp_entry.grid(row=1, column=1, sticky="w", padx=5)

ttk.Button(filter_frame, text="Применить", command=apply_filter).grid(
    row=2, columnspan=2, pady=(5), ipadx=35)
ttk.Button(filter_frame, text="Сбросить", command=reset_filter).grid(
    row=3, columnspan=2, ipadx=42)

# --- РАМКА 3: Таблица записей ---
tree_frame = ttk.Frame(root)
tree_frame.pack(padx=10, fill="both", expand=True)

columns = ("date", "temp", "desc", "rain")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
tree.heading("date", text="Дата")
tree.heading("temp", text="Температура")
tree.heading("desc", text="Описание")
tree.heading("rain", text="Осадки")

tree.column("date", width=120)
tree.column("temp", width=80)
tree.column("desc", width=400)
tree.column("rain", width=80)

# Полоса прокрутки для таблицы
yscroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
yscroll.pack(side="right", fill="y")
tree.configure(yscrollcommand=yscroll.set)
tree.pack(fill="both", expand=True)

# Заполняем таблицу данными из файла при запуске
for rec in records:
    tree.insert("", tk.END,
                values=(rec["date"], rec["temp"], rec["desc"], rec["rain"]))

# --- Запуск приложения ---
root.mainloop()
