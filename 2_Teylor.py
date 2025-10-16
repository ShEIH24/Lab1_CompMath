import tkinter as tk
from tkinter import ttk, scrolledtext
import math
from math import sqrt, pi
from scipy.special import erf as scipy_erf
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


def erf_integer_factorial(x, max_terms=100):
    """Вычисление erf(x) с использованием целочисленного факториала"""
    result = 0.0
    terms = []

    for n in range(max_terms):
        sign = (-1) ** n
        power = x ** (2 * n + 1)

        # Вычисляем факториал вручную через целые числа
        fact = 1
        for i in range(1, n + 1):
            fact *= i

        term = sign * power / (fact * (2 * n + 1))
        result += term
        terms.append(term)

        if abs(term) < 1e-15:
            break

    return (2 / sqrt(pi)) * result, terms


def erf_float_factorial(x, max_terms=100):
    """Вычисление erf(x) с использованием вещественного факториала"""
    result = 0.0
    terms = []

    for n in range(max_terms):
        sign = (-1) ** n
        power = x ** (2 * n + 1)
        fact = math.gamma(n + 1)

        term = sign * power / (fact * (2 * n + 1))
        result += term
        terms.append(term)

        if abs(term) < 1e-15:
            break

    return (2 / sqrt(pi)) * result, terms


def erf_recurrent_relation(x, max_terms=100):
    """Вычисление erf(x) с использованием рекуррентного соотношения"""
    result = 0.0
    terms = []

    a_n = x
    result += a_n
    terms.append(a_n)

    for n in range(1, max_terms):
        k = (-x * x) / (n * (2 * n + 1))
        a_n = a_n * k

        result += a_n
        terms.append(a_n)

        if abs(a_n) < 1e-15:
            break

    return (2 / sqrt(pi)) * result, terms


class ErfCalculatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Анализ вычисления функции erf(x)")
        self.root.geometry("1400x900")

        # Создаем notebook для вкладок
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)

        # Вкладки
        self.tab_main = ttk.Frame(self.notebook)
        self.tab_comparison = ttk.Frame(self.notebook)
        self.tab_convergence = ttk.Frame(self.notebook)
        self.tab_terms = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_main, text='Основные результаты')
        self.notebook.add(self.tab_comparison, text='Сравнение методов')
        self.notebook.add(self.tab_convergence, text='Сходимость')
        self.notebook.add(self.tab_terms, text='Члены ряда')

        self.create_main_tab()
        self.create_comparison_tab()
        self.create_convergence_tab()
        self.create_terms_tab()

        # Вычисляем результаты для x=3
        self.calculate_results(3.0)

    def create_main_tab(self):
        """Создание главной вкладки с результатами"""
        # Фрейм для ввода
        input_frame = ttk.LabelFrame(self.tab_main, text="Параметры", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(input_frame, text="Значение x:").grid(row=0, column=0, padx=5)
        self.x_entry = ttk.Entry(input_frame, width=10)
        self.x_entry.insert(0, "3.0")
        self.x_entry.grid(row=0, column=1, padx=5)

        ttk.Button(input_frame, text="Вычислить", command=self.on_calculate).grid(row=0, column=2, padx=10)

        # Таблица результатов
        table_frame = ttk.LabelFrame(self.tab_main, text="Результаты вычислений", padding=10)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('method', 'result', 'error', 'terms')
        self.results_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=5)

        self.results_tree.heading('method', text='Метод')
        self.results_tree.heading('result', text='Результат')
        self.results_tree.heading('error', text='Погрешность')
        self.results_tree.heading('terms', text='Кол-во членов')

        self.results_tree.column('method', width=250)
        self.results_tree.column('result', width=200)
        self.results_tree.column('error', width=150)
        self.results_tree.column('terms', width=120)

        scrollbar = ttk.Scrollbar(table_frame, orient='vertical', command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)

        self.results_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Текстовая область для дополнительной информации
        info_frame = ttk.LabelFrame(self.tab_main, text="Детальная информация", padding=10)
        info_frame.pack(fill='both', expand=True, padx=10, pady=5)

        self.info_text = scrolledtext.ScrolledText(info_frame, height=10, wrap=tk.WORD)
        self.info_text.pack(fill='both', expand=True)

    def create_comparison_tab(self):
        """Создание вкладки для сравнения методов"""
        # График погрешностей для разных x
        self.fig_comparison = Figure(figsize=(12, 6))
        self.canvas_comparison = FigureCanvasTkAgg(self.fig_comparison, self.tab_comparison)
        self.canvas_comparison.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=10)

    def create_convergence_tab(self):
        """Создание вкладки для анализа сходимости"""
        self.fig_convergence = Figure(figsize=(12, 8))
        self.canvas_convergence = FigureCanvasTkAgg(self.fig_convergence, self.tab_convergence)
        self.canvas_convergence.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=10)

    def create_terms_tab(self):
        """Создание вкладки для анализа членов ряда"""
        # Таблица членов ряда
        table_frame = ttk.LabelFrame(self.tab_terms, text="Первые члены ряда", padding=10)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('index', 'int_fact', 'float_fact', 'recurrent')
        self.terms_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)

        self.terms_tree.heading('index', text='Индекс n')
        self.terms_tree.heading('int_fact', text='Целочисл. факт.')
        self.terms_tree.heading('float_fact', text='Вещ. факт.')
        self.terms_tree.heading('recurrent', text='Рекуррентное')

        self.terms_tree.column('index', width=100)
        self.terms_tree.column('int_fact', width=250)
        self.terms_tree.column('float_fact', width=250)
        self.terms_tree.column('recurrent', width=250)

        scrollbar = ttk.Scrollbar(table_frame, orient='vertical', command=self.terms_tree.yview)
        self.terms_tree.configure(yscrollcommand=scrollbar.set)

        self.terms_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

    def calculate_results(self, x):
        """Вычисление результатов для заданного x"""
        # Вычисления
        result_int, terms_int = erf_integer_factorial(x, 50)
        result_float, terms_float = erf_float_factorial(x, 50)
        result_rec, terms_rec = erf_recurrent_relation(x, 50)
        exact = scipy_erf(x)

        # Сохраняем результаты
        self.current_results = {
            'x': x,
            'exact': exact,
            'int': (result_int, terms_int),
            'float': (result_float, terms_float),
            'rec': (result_rec, terms_rec)
        }

        self.update_main_tab()
        self.update_comparison_tab()
        self.update_convergence_tab()
        self.update_terms_tab()

    def update_main_tab(self):
        """Обновление главной вкладки"""
        # Очищаем таблицу
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        x = self.current_results['x']
        exact = self.current_results['exact']

        # Заполняем таблицу
        methods = [
            ('Целочисленный факториал', 'int'),
            ('Вещественный факториал', 'float'),
            ('Рекуррентное соотношение', 'rec')
        ]

        for method_name, key in methods:
            result, terms = self.current_results[key]
            error = abs(result - exact)
            self.results_tree.insert('', 'end', values=(
                method_name,
                f"{result:.15f}",
                f"{error:.2e}",
                len(terms)
            ))

        self.results_tree.insert('', 'end', values=(
            'Точное значение (scipy)',
            f"{exact:.15f}",
            '-',
            '-'
        ))

        # Обновляем текстовую информацию
        self.info_text.delete('1.0', tk.END)
        info = f"АНАЛИЗ ДЛЯ x = {x}\n\n"
        info += f"Точное значение: {exact:.15f}\n\n"

        for method_name, key in methods:
            result, terms = self.current_results[key]
            error = abs(result - exact)
            info += f"{method_name}:\n"
            info += f"  Результат: {result:.15f}\n"
            info += f"  Погрешность: {error:.2e}\n"
            info += f"  Количество членов: {len(terms)}\n"
            info += f"  Сходимость на {len(terms)}-м члене\n\n"

        # Первые три члена ряда
        info += "\nПЕРВЫЕ ТРИ ЧЛЕНА РЯДА:\n\n"
        for method_name, key in methods:
            _, terms = self.current_results[key]
            info += f"{method_name}:\n"
            for i in range(min(3, len(terms))):
                info += f"  a_{i} = {terms[i]:.15f}\n"
            info += "\n"

        # Проверка идентичности методов
        result_int, _ = self.current_results['int']
        result_float, _ = self.current_results['float']
        result_rec, _ = self.current_results['rec']

        info += "\nСРАВНЕНИЕ РЕЗУЛЬТАТОВ:\n"
        info += f"Разница (int - float): {abs(result_int - result_float):.2e}\n"
        info += f"Разница (int - rec): {abs(result_int - result_rec):.2e}\n"
        info += f"Разница (float - rec): {abs(result_float - result_rec):.2e}\n"

        self.info_text.insert('1.0', info)

    def update_comparison_tab(self):
        """Обновление графика сравнения методов"""
        self.fig_comparison.clear()

        # Вычисляем для разных значений x
        x_values = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
        errors_int = []
        errors_float = []
        errors_rec = []

        for x in x_values:
            exact = scipy_erf(x)
            result_int, _ = erf_integer_factorial(x, 50)
            result_float, _ = erf_float_factorial(x, 50)
            result_rec, _ = erf_recurrent_relation(x, 50)

            errors_int.append(abs(result_int - exact))
            errors_float.append(abs(result_float - exact))
            errors_rec.append(abs(result_rec - exact))

        # График погрешностей
        ax = self.fig_comparison.add_subplot(111)

        # Используем разные стили для видимости наложения
        ax.semilogy(x_values, errors_int, 'o-', label='Целочисл. факториал',
                    linewidth=3, markersize=10, alpha=0.7, color='blue')
        ax.semilogy(x_values, errors_float, 's--', label='Вещ. факториал',
                    linewidth=2, markersize=8, alpha=0.7, color='red')
        ax.semilogy(x_values, errors_rec, '^:', label='Рекуррентное',
                    linewidth=2, markersize=8, alpha=0.7, color='green')

        ax.set_xlabel('Значение x', fontsize=12)
        ax.set_ylabel('Абсолютная погрешность', fontsize=12)
        ax.set_title(
            'Сравнение погрешностей различных методов вычисления erf(x)',
            fontsize=14, fontweight='bold')
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3)

        self.fig_comparison.tight_layout()
        self.canvas_comparison.draw()

    def update_convergence_tab(self):
        """Обновление графиков сходимости"""
        self.fig_convergence.clear()

        x = self.current_results['x']

        # Получаем члены рядов
        _, terms_int = self.current_results['int']
        _, terms_float = self.current_results['float']
        _, terms_rec = self.current_results['rec']

        # График 1: Абсолютные значения членов ряда
        ax1 = self.fig_convergence.add_subplot(211)

        indices_int = range(len(terms_int))
        indices_float = range(len(terms_float))
        indices_rec = range(len(terms_rec))

        # Используем разные стили для лучшей видимости
        ax1.semilogy(indices_int, [abs(t) for t in terms_int], 'o-',
                     label='Целочисл. факториал', alpha=0.8, linewidth=2.5,
                     markersize=7, color='blue')
        ax1.semilogy(indices_float, [abs(t) for t in terms_float], 's--',
                     label='Вещ. факториал', alpha=0.7, linewidth=2,
                     markersize=6, color='red')
        ax1.semilogy(indices_rec, [abs(t) for t in terms_rec], '^:',
                     label='Рекуррентное', alpha=0.7, linewidth=2,
                     markersize=6, color='green')

        ax1.axhline(y=1e-15, color='purple', linestyle='--', linewidth=2,
                    label='Критерий сходимости (10⁻¹⁵)')
        ax1.set_xlabel('Номер члена ряда (n)', fontsize=11)
        ax1.set_ylabel('|aₙ|', fontsize=11)
        ax1.set_title(f'Сходимость ряда для x = {x}',
                      fontsize=13, fontweight='bold')
        ax1.legend(fontsize=10)
        ax1.grid(True, alpha=0.3)

        # График 2: Накопленная сумма
        ax2 = self.fig_convergence.add_subplot(212)
        exact = self.current_results['exact']

        cumsum_int = [(2 / sqrt(pi)) * sum(terms_int[:i + 1]) for i in range(len(terms_int))]
        cumsum_float = [(2 / sqrt(pi)) * sum(terms_float[:i + 1]) for i in range(len(terms_float))]
        cumsum_rec = [(2 / sqrt(pi)) * sum(terms_rec[:i + 1]) for i in range(len(terms_rec))]

        ax2.plot(indices_int, cumsum_int, 'o-', label='Целочисл. факториал',
                 alpha=0.8, markersize=6, linewidth=2.5, color='blue')
        ax2.plot(indices_float, cumsum_float, 's--', label='Вещ. факториал',
                 alpha=0.7, markersize=5, linewidth=2, color='red')
        ax2.plot(indices_rec, cumsum_rec, '^:', label='Рекуррентное',
                 alpha=0.7, markersize=5, linewidth=2, color='green')
        ax2.axhline(y=exact, color='purple', linestyle='--',
                    label='Точное значение', linewidth=2)

        ax2.set_xlabel('Номер члена ряда (n)', fontsize=11)
        ax2.set_ylabel('Частичная сумма', fontsize=11)
        ax2.set_title('Накопленная сумма ряда', fontsize=13, fontweight='bold')
        ax2.legend(fontsize=10)
        ax2.grid(True, alpha=0.3)

        self.fig_convergence.tight_layout()
        self.canvas_convergence.draw()

    def update_terms_tab(self):
        """Обновление таблицы членов ряда"""
        # Очищаем таблицу
        for item in self.terms_tree.get_children():
            self.terms_tree.delete(item)

        _, terms_int = self.current_results['int']
        _, terms_float = self.current_results['float']
        _, terms_rec = self.current_results['rec']

        max_terms = max(len(terms_int), len(terms_float), len(terms_rec))

        for i in range(min(20, max_terms)):
            val_int = f"{terms_int[i]:.15e}" if i < len(terms_int) else "-"
            val_float = f"{terms_float[i]:.15e}" if i < len(terms_float) else "-"
            val_rec = f"{terms_rec[i]:.15e}" if i < len(terms_rec) else "-"

            self.terms_tree.insert('', 'end', values=(i, val_int, val_float, val_rec))

    def on_calculate(self):
        """Обработчик кнопки вычисления"""
        try:
            x = float(self.x_entry.get())
            if x < 0:
                raise ValueError("x должен быть неотрицательным")
            self.calculate_results(x)
        except ValueError as e:
            self.info_text.delete('1.0', tk.END)
            self.info_text.insert('1.0', f"Ошибка: {e}")


def main():
    root = tk.Tk()
    app = ErfCalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()