#!/usr/bin/env python3
"""
Визуализатор Manchester-кодированного сигнала

Читает CSV файл с сигналом и строит графики
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys


class SignalVisualizer:
    """Класс для визуализации сигналов"""

    def __init__(self, csv_file):
        """
        Инициализация визуализатора

        Args:
            csv_file: путь к CSV файлу с данными сигнала
        """
        self.csv_file = csv_file
        self.data = None
        self.time = None
        self.amplitude = None
        self.load_data()

    def load_data(self):
        """Загружает данные из CSV файла"""
        print(f"Загрузка данных из: {self.csv_file}")
        self.data = pd.read_csv(self.csv_file)

        # Проверяем наличие необходимых колонок
        if 'Time' in self.data.columns and 'Amplitude' in self.data.columns:
            self.time = self.data['Time'].values
            self.amplitude = self.data['Amplitude'].values
        else:
            raise ValueError("CSV файл должен содержать колонки 'Time' и 'Amplitude'")

        print(f"Загружено отсчетов: {len(self.amplitude)}")
        print(f"Временной диапазон: {self.time[0]:.9f} - {self.time[-1]:.9f} сек")

    def plot_full_signal(self, output_file='signal_full.png', max_points=10000):
        """
        Строит график полного сигнала

        Args:
            output_file: имя выходного файла
            max_points: максимальное количество точек для отображения
        """
        plt.figure(figsize=(14, 6))

        # Если точек слишком много, делаем прореживание для отображения
        if len(self.time) > max_points:
            step = len(self.time) // max_points
            time_plot = self.time[::step]
            amplitude_plot = self.amplitude[::step]
            print(f"Прореживание: отображается каждый {step}-й отсчет")
        else:
            time_plot = self.time
            amplitude_plot = self.amplitude

        # Преобразуем время в микросекунды для удобства
        time_us = time_plot * 1e6

        plt.plot(time_us, amplitude_plot, linewidth=0.8, color='blue')
        plt.xlabel('Время (мкс)', fontsize=12)
        plt.ylabel('Амплитуда', fontsize=12)
        plt.title('Manchester-кодированный сигнал Ethernet пакета (10 Mbit/s)', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.ylim(-0.2, 1.2)

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"График полного сигнала сохранен: {output_file}")
        plt.close()

    def plot_zoomed_signal(self, output_file='signal_zoomed.png', start_us=0, duration_us=10):
        """
        Строит увеличенный график сигнала для детального просмотра

        Args:
            output_file: имя выходного файла
            start_us: начальное время в микросекундах
            duration_us: длительность отображаемого участка в микросекундах
        """
        # Конвертируем в секунды
        start_sec = start_us * 1e-6
        end_sec = start_sec + duration_us * 1e-6

        # Находим индексы для нужного диапазона
        mask = (self.time >= start_sec) & (self.time <= end_sec)
        time_zoom = self.time[mask]
        amplitude_zoom = self.amplitude[mask]

        if len(time_zoom) == 0:
            print(f"Внимание: нет данных в диапазоне {start_us}-{start_us+duration_us} мкс")
            return

        plt.figure(figsize=(14, 6))

        # Преобразуем в микросекунды
        time_us = time_zoom * 1e6

        plt.step(time_us, amplitude_zoom, where='post', linewidth=1.5, color='darkblue')
        plt.xlabel('Время (мкс)', fontsize=12)
        plt.ylabel('Амплитуда', fontsize=12)
        plt.title(f'Детальный вид Manchester сигнала ({start_us}-{start_us+duration_us} мкс)',
                  fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.ylim(-0.2, 1.2)

        # Добавляем горизонтальные линии для уровней
        plt.axhline(y=0, color='red', linestyle='--', alpha=0.5, linewidth=0.8, label='Логический 0')
        plt.axhline(y=1, color='green', linestyle='--', alpha=0.5, linewidth=0.8, label='Логическая 1')
        plt.legend()

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"Увеличенный график сигнала сохранен: {output_file}")
        plt.close()

    def plot_combined(self, output_file='signal_combined.png'):
        """
        Строит комбинированный график: полный сигнал и увеличенный фрагмент

        Args:
            output_file: имя выходного файла
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

        # График 1: Полный сигнал
        max_points = 10000
        if len(self.time) > max_points:
            step = len(self.time) // max_points
            time_plot = self.time[::step]
            amplitude_plot = self.amplitude[::step]
        else:
            time_plot = self.time
            amplitude_plot = self.amplitude

        time_us_full = time_plot * 1e6
        ax1.plot(time_us_full, amplitude_plot, linewidth=0.8, color='blue')
        ax1.set_xlabel('Время (мкс)', fontsize=11)
        ax1.set_ylabel('Амплитуда', fontsize=11)
        ax1.set_title('Полный Manchester сигнал', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(-0.2, 1.2)

        # График 2: Увеличенный фрагмент (первые 5 мкс)
        duration_us = min(5, (self.time[-1] - self.time[0]) * 1e6 * 0.1)
        end_sec = self.time[0] + duration_us * 1e-6
        mask = (self.time >= self.time[0]) & (self.time <= end_sec)
        time_zoom = self.time[mask]
        amplitude_zoom = self.amplitude[mask]

        time_us_zoom = time_zoom * 1e6
        ax2.step(time_us_zoom, amplitude_zoom, where='post', linewidth=1.5, color='darkblue')
        ax2.set_xlabel('Время (мкс)', fontsize=11)
        ax2.set_ylabel('Амплитуда', fontsize=11)
        ax2.set_title(f'Детальный вид (первые {duration_us:.1f} мкс)', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(-0.2, 1.2)
        ax2.axhline(y=0, color='red', linestyle='--', alpha=0.5, linewidth=0.8)
        ax2.axhline(y=1, color='green', linestyle='--', alpha=0.5, linewidth=0.8)

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"Комбинированный график сохранен: {output_file}")
        plt.close()

    def get_signal_stats(self):
        """Возвращает статистику сигнала"""
        return {
            'samples': len(self.amplitude),
            'duration_us': (self.time[-1] - self.time[0]) * 1e6,
            'duration_ms': (self.time[-1] - self.time[0]) * 1e3,
            'sample_rate_MHz': len(self.amplitude) / (self.time[-1] - self.time[0]) / 1e6,
            'min_amplitude': np.min(self.amplitude),
            'max_amplitude': np.max(self.amplitude),
            'mean_amplitude': np.mean(self.amplitude)
        }


def main():
    """Главная функция"""
    if len(sys.argv) < 2:
        print("Использование: python signal_visualizer.py <signal.csv>")
        sys.exit(1)

    csv_file = sys.argv[1]

    print("=" * 70)
    print("Визуализатор Manchester-кодированного сигнала")
    print("=" * 70)
    print()

    # Создаем визуализатор
    visualizer = SignalVisualizer(csv_file)

    # Выводим статистику
    stats = visualizer.get_signal_stats()
    print("\n=== СТАТИСТИКА СИГНАЛА ===")
    print(f"Количество отсчетов: {stats['samples']}")
    print(f"Длительность: {stats['duration_us']:.2f} мкс ({stats['duration_ms']:.4f} мс)")
    print(f"Частота дискретизации: {stats['sample_rate_MHz']:.2f} МГц")
    print(f"Диапазон амплитуд: {stats['min_amplitude']:.2f} - {stats['max_amplitude']:.2f}")
    print(f"Средняя амплитуда: {stats['mean_amplitude']:.3f}")

    # Строим графики
    print("\n=== ПОСТРОЕНИЕ ГРАФИКОВ ===")
    visualizer.plot_combined()
    visualizer.plot_full_signal()
    visualizer.plot_zoomed_signal()

    print("\nГотово!")


if __name__ == '__main__':
    main()
