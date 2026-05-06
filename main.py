import json
import os
from datetime import datetime
from tkinter import ttk, messagebox
import tkinter as tk

DATA_FILE = "data.json"

def load_records():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_records(records):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=4)

def validate_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def validate_temperature(temp_str):
    try:
        float(temp_str)
        return True
    except ValueError:
        return False

def validate_description(desc):
    return bool(desc.strip())

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.root.geometry("800x600")

        self.records = load_records()
        self.filtered_records = self.records.copy()

        input_frame = ttk.LabelFrame(root, text="Новая запись", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w")
        self.date_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.date_var, width=15).grid(row=0, column=1, padx=5)

        ttk.Label(input_frame, text="Температура:").grid(row=1, column=0, sticky="w")
        self.temp_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.temp_var, width=15).grid(row=1, column=1, padx=5)

        ttk.Label(input_frame, text="Описание:").grid(row=2, column=0, sticky="w")
        self.desc_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.desc_var, width=40).grid(row=2, column=1, padx=5)

        self.precipitation_var = tk.BooleanVar()
        ttk.Checkbutton(input_frame, text="Осадки", variable=self.precipitation_var).grid(row=3, column=1, sticky="w")

        ttk.Button(input_frame, text="Добавить запись", command=self.add_record).grid(row=4, column=1, pady=10, sticky="e")

        filter_frame = ttk.LabelFrame(root, text="Фильтры", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="По дате (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w")
        self.filter_date_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.filter_date_var, width=15).grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="Температура выше:").grid(row=0, column=2, sticky="w")
        self.filter_temp_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.filter_temp_var, width=8).grid(row=0, column=3, padx=5)

        ttk.Button(filter_frame, text="Применить", command=self.apply_filters).grid(row=0, column=4, padx=10)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filters).grid(row=0, column=5)

        btn_frame = ttk.Frame(root, padding=5)
        btn_frame.pack(fill="x", padx=10)
        ttk.Button(btn_frame, text="Сохранить в файл", command=self.save_to_file).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Загрузить из файла", command=self.load_from_file).pack(side="left", padx=5)

        tree_frame = ttk.Frame(root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("date", "temp", "desc", "rain")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("rain", text="Осадки")
        self.tree.column("date", width=100)
        self.tree.column("temp", width=100)
        self.tree.column("desc", width=300)
        self.tree.column("rain", width=80)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.update_table()

    def update_table(self):
        """Обновляет таблицу в соответствии с текущими записями (filtered_records)."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        for rec in self.filtered_records:
            rain = "Да" if rec.get("precipitation") else "Нет"
            self.tree.insert("", "end", values=(rec["date"], rec["temperature"], rec["description"], rain))

    def add_record(self):
        date = self.date_var.get().strip()
        temp = self.temp_var.get().strip()
        desc = self.desc_var.get().strip()
        precip = self.precipitation_var.get()

        if not validate_date(date):
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД (например, 2026-05-05).")
            return
        if not validate_temperature(temp):
            messagebox.showerror("Ошибка", "Температура должна быть числом.")
            return
        if not validate_description(desc):
            messagebox.showerror("Ошибка", "Описание не может быть пустым.")
            return

        record = {
            "date": date,
            "temperature": float(temp),
            "description": desc,
            "precipitation": precip
        }

        self.records.append(record)
        self.filtered_records = self.records.copy()  # сброс фильтра после добавления
        self.update_table()

        self.date_var.set("")
        self.temp_var.set("")
        self.desc_var.set("")
        self.precipitation_var.set(False)

    def apply_filters(self):
        date_filter = self.filter_date_var.get().strip()
        temp_filter = self.filter_temp_var.get().strip()

        filtered = self.records.copy()

        if date_filter:
            if not validate_date(date_filter):
                messagebox.showerror("Ошибка", "Неверный формат даты для фильтра.")
                return
            filtered = [r for r in filtered if r["date"] == date_filter]

        if temp_filter:
            try:
                threshold = float(temp_filter)
            except ValueError:
                messagebox.showerror("Ошибка", "Температурный порог должен быть числом.")
                return
            filtered = [r for r in filtered if r["temperature"] > threshold]

        self.filtered_records = filtered
        self.update_table()

    def reset_filters(self):
        self.filter_date_var.set("")
        self.filter_temp_var.set("")
        self.filtered_records = self.records.copy()
        self.update_table()

    def save_to_file(self):
        save_records(self.records)
        messagebox.showinfo("Сохранено", f"Данные сохранены в {DATA_FILE}")

    def load_from_file(self):
        self.records = load_records()
        self.filtered_records = self.records.copy()
        self.update_table()
        messagebox.showinfo("Загружено", f"Данные загружены из {DATA_FILE}")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()