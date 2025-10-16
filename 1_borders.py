import numpy as np
import tkinter as tk
from tkinter import ttk, scrolledtext
from decimal import Decimal, getcontext
import threading


class MachinePrecisionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Анализ машинной точности вещественных чисел")
        self.root.geometry("900x700")

        # Создаем notebook для вкладок
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Создаем вкладки
        self.create_main_tab()
        self.create_comparison_tab()
        self.create_problems_tab()

        # Кнопка запуска анализа
        self.run_button = tk.Button(
            root,
            text="Запустить анализ",
            command=self.run_analysis,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 12, "bold"),
            pady=10
        )
        self.run_button.pack(pady=10)

    def create_main_tab(self):
        """Основная вкладка с анализом точности"""
        main_frame = ttk.Frame(self.notebook)
        self.notebook.add(main_frame, text="Основной анализ")

        # Заголовок
        title = tk.Label(
            main_frame,
            text="Анализ машинной точности вещественных чисел",
            font=("Arial", 14, "bold"),
            pady=10
        )
        title.pack()

        # Текстовое поле с прокруткой
        self.main_text = scrolledtext.ScrolledText(
            main_frame,
            wrap=tk.WORD,
            width=100,
            height=30,
            font=("Courier", 10)
        )
        self.main_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

    def create_comparison_tab(self):
        """Вкладка со сравнительной таблицей"""
        comp_frame = ttk.Frame(self.notebook)
        self.notebook.add(comp_frame, text="Сравнительная таблица")

        title = tk.Label(
            comp_frame,
            text="Сравнение типов данных",
            font=("Arial", 14, "bold"),
            pady=10
        )
        title.pack()

        # Создаем таблицу
        columns = ("Тип", "Биты", "Мин. число", "Макс. число", "Машин. точность")
        self.tree = ttk.Treeview(comp_frame, columns=columns, show="headings", height=10)

        # Настраиваем заголовки
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor=tk.CENTER)

        self.tree.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Добавляем scrollbar
        scrollbar = ttk.Scrollbar(comp_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def create_problems_tab(self):
        """Вкладка с демонстрацией проблем"""
        prob_frame = ttk.Frame(self.notebook)
        self.notebook.add(prob_frame, text="Проблемы арифметики")

        title = tk.Label(
            prob_frame,
            text="Демонстрация проблем машинной арифметики",
            font=("Arial", 14, "bold"),
            pady=10
        )
        title.pack()

        self.problems_text = scrolledtext.ScrolledText(
            prob_frame,
            wrap=tk.WORD,
            width=100,
            height=25,
            font=("Courier", 10)
        )
        self.problems_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

    def run_analysis(self):
        """Запускает анализ в отдельном потоке"""
        self.run_button.config(state=tk.DISABLED, text="Выполняется анализ...")

        # Очищаем предыдущие результаты
        self.main_text.delete(1.0, tk.END)
        self.problems_text.delete(1.0, tk.END)
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Запускаем анализ в отдельном потоке
        thread = threading.Thread(target=self.perform_analysis)
        thread.daemon = True
        thread.start()

    def perform_analysis(self):
        """Выполняет весь анализ"""
        try:
            self.analyze_float64()
            self.analyze_float32()
            self.analyze_decimal()
            self.create_comparison_table()
            self.demonstrate_problems()

            self.root.after(0, lambda: self.run_button.config(
                state=tk.NORMAL,
                text="Запустить анализ"
            ))
        except Exception as e:
            self.append_main(f"\n\nОшибка: {str(e)}")
            self.root.after(0, lambda: self.run_button.config(
                state=tk.NORMAL,
                text="Запустить анализ"
            ))

    def append_main(self, text):
        """Добавляет текст в основное поле"""
        self.main_text.insert(tk.END, text)
        self.main_text.see(tk.END)
        self.root.update_idletasks()

    def append_problems(self, text):
        """Добавляет текст в поле проблем"""
        self.problems_text.insert(tk.END, text)
        self.problems_text.see(tk.END)
        self.root.update_idletasks()

    def append_tests(self, text):
        """Добавляет текст в поле тестов"""
        self.tests_text.insert(tk.END, text)
        self.tests_text.see(tk.END)
        self.root.update_idletasks()

    def analyze_float64(self):
        """Анализирует float64"""
        self.append_main("=" * 70 + "\n")
        self.append_main("1. ОДИНАРНАЯ ТОЧНОСТЬ (float64, 64-бита)\n")
        self.append_main("=" * 70 + "\n\n")

        machine_zero = self.find_machine_zero_iterative(np.float64)
        self.append_main(f"Машинный ноль (итеративно):\n  {machine_zero}\n\n")

        info = np.finfo(np.float64)
        self.append_main(f"Наименьшее нормализованное число:\n  {info.tiny}\n\n")
        self.append_main(f"Наименьшее положительное число:\n  {np.nextafter(np.float64(0), np.float64(1))}\n\n")
        self.append_main(f"Машинная точность (epsilon):\n  {info.eps}\n\n")

        machine_inf = self.find_machine_infinity_iterative(np.float64)
        self.append_main(f"Машинная бесконечность (итеративно):\n  {machine_inf}\n\n")
        self.append_main(f"Максимальное конечное число:\n  {info.max}\n\n")

    def analyze_float32(self):
        """Анализирует float32"""
        self.append_main("=" * 70 + "\n")
        self.append_main("2. СТАНДАРТНАЯ ТОЧНОСТЬ (float32, 32-бита)\n")
        self.append_main("=" * 70 + "\n\n")

        machine_zero = self.find_machine_zero_iterative(np.float32)
        self.append_main(f"Машинный ноль (итеративно):\n  {machine_zero}\n\n")

        info = np.finfo(np.float32)
        self.append_main(f"Наименьшее нормализованное число:\n  {info.tiny}\n\n")
        self.append_main(f"Машинная точность (epsilon):\n  {info.eps}\n\n")

        machine_inf = self.find_machine_infinity_iterative(np.float32)
        self.append_main(f"Машинная бесконечность (итеративно):\n  {machine_inf}\n\n")
        self.append_main(f"Максимальное конечное число:\n  {info.max}\n\n")

    def analyze_decimal(self):
        """Анализирует Decimal"""
        self.append_main("=" * 70 + "\n")
        self.append_main("3. ВЫСОКАЯ ТОЧНОСТЬ (Decimal)\n")
        self.append_main("=" * 70 + "\n\n")

        getcontext().prec = 50
        self.append_main(f"Текущая точность Decimal: {getcontext().prec} знаков\n\n")

        smallest = Decimal('1e-' + str(getcontext().prec - 1))
        self.append_main(f"Наименьшее представимое число:\n  {smallest}\n\n")

        largest = Decimal('9' * getcontext().prec + 'e+' + str(getcontext().prec))
        self.append_main(f"Наибольшее представимое число:\n  {largest}\n\n")

    def find_machine_zero_iterative(self, dtype):
        """Находит машинный ноль итеративно"""
        x = dtype(1.0)
        prev_x = x

        while x > 0:
            prev_x = x
            x = x / dtype(2.0)
            if x == prev_x:
                break

        return prev_x

    def find_machine_infinity_iterative(self, dtype):
        """Находит машинную бесконечность итеративно"""
        x = dtype(1.0)
        prev_x = x

        while not np.isinf(x):
            prev_x = x
            x = x * dtype(2.0)
            if x == prev_x:
                break

        return prev_x

    def create_comparison_table(self):
        """Создает сравнительную таблицу"""
        types_data = []

        for dtype in [np.float32, np.float64]:
            info = np.finfo(dtype)
            types_data.append((
                dtype.__name__,
                info.bits,
                f"{info.tiny:.2e}",
                f"{info.max:.2e}",
                f"{info.eps:.2e}"
            ))

        for data in types_data:
            self.tree.insert("", tk.END, values=data)

    def demonstrate_problems(self):
        """Демонстрирует проблемы арифметики"""
        self.append_problems("=" * 70 + "\n")
        self.append_problems("ДЕМОНСТРАЦИЯ ПРОБЛЕМ МАШИННОЙ АРИФМЕТИКИ\n")
        self.append_problems("=" * 70 + "\n\n")

        # Исчезновение порядка
        self.append_problems("1. ИСЧЕЗНОВЕНИЕ ПОРЯДКА (Underflow)\n")
        self.append_problems("-" * 70 + "\n")
        small_num = np.float64(1e-200)
        very_small = small_num * small_num
        self.append_problems(f"Вычисление: 1e-200 * 1e-200\n")
        self.append_problems(f"Результат: {very_small}\n")
        self.append_problems(f"Ожидалось: ~1e-400\n\n")

        # Переполнение
        self.append_problems("2. ПЕРЕПОЛНЕНИЕ (Overflow)\n")
        self.append_problems("-" * 70 + "\n")
        large_num = np.float64(1e200)
        very_large = large_num * large_num
        self.append_problems(f"Вычисление: 1e200 * 1e200\n")
        self.append_problems(f"Результат: {very_large}\n")
        self.append_problems(f"Ожидалось: 1e400 (но получили бесконечность)\n\n")

        # Потеря точности
        self.append_problems("3. ПОТЕРЯ ТОЧНОСТИ\n")
        self.append_problems("-" * 70 + "\n")
        big = np.float64(1e16)
        small = np.float64(1.0)
        result = big + small - big
        self.append_problems(f"Вычисление: (1e16 + 1.0) - 1e16\n")
        self.append_problems(f"Результат: {result}\n")
        self.append_problems(f"Ожидалось: 1.0\n")
        self.append_problems(f"Объяснение: При сложении чисел разных порядков\n")
        self.append_problems(f"меньшее число может быть потеряно из-за\n")
        self.append_problems(f"ограниченной точности представления.\n\n")


def main():
    root = tk.Tk()
    app = MachinePrecisionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()