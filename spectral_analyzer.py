#!/usr/bin/env python3
"""
Спектральный анализатор для Manchester-кодированного сигнала

Выполняет БПФ (быстрое преобразование Фурье) и анализирует
спектральные характеристики сигнала
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys


class SpectralAnalyzer:
    """Класс для спектрального анализа сигналов"""

    def __init__(self, csv_file, bit_rate=10e6):
        """
        Инициализация анализатора

        Args:
            csv_file: путь к CSV файлу с данными сигнала
            bit_rate: скорость передачи данных (по умолчанию 10 Mbit/s)
        """
        self.csv_file = csv_file
        self.bit_rate = bit_rate
        self.data = None
        self.time = None
        self.amplitude = None
        self.frequencies = None
        self.spectrum = None
        self.load_data()

    def load_data(self):
        """Загружает данные из CSV файла"""
        print(f"Загрузка данных из: {self.csv_file}")
        self.data = pd.read_csv(self.csv_file)

        if 'Time' in self.data.columns and 'Amplitude' in self.data.columns:
            self.time = self.data['Time'].values
            self.amplitude = self.data['Amplitude'].values
        else:
            raise ValueError("CSV файл должен содержать колонки 'Time' и 'Amplitude'")

        print(f"Загружено отсчетов: {len(self.amplitude)}")

    def compute_fft(self):
        """
        Вычисляет БПФ (быстрое преобразование Фурье) сигнала

        Returns:
            tuple: (frequencies, spectrum) - массивы частот и амплитуд спектра
        """
        N = len(self.amplitude)

        # Вычисляем шаг по времени
        if N > 1:
            dt = (self.time[-1] - self.time[0]) / (N - 1)
        else:
            raise ValueError("Недостаточно данных для анализа")

        # Выполняем БПФ
        fft_result = np.fft.fft(self.amplitude)
        frequencies = np.fft.fftfreq(N, d=dt)

        # Берем только положительные частоты (для вещественного сигнала)
        positive_freq_idx = frequencies >= 0
        self.frequencies = frequencies[positive_freq_idx]

        # Вычисляем амплитудный спектр (нормированный)
        self.spectrum = np.abs(fft_result[positive_freq_idx]) / N

        print(f"\n=== БПФ АНАЛИЗ ===")
        print(f"Количество точек БПФ: {N}")
        print(f"Частота дискретизации: {1/dt/1e6:.2f} МГц")
        print(f"Частотное разрешение: {self.frequencies[1]/1e3:.3f} кГц")
        print(f"Максимальная частота (Найквиста): {self.frequencies[-1]/1e6:.2f} МГц")

        return self.frequencies, self.spectrum

    def save_spectrum(self, output_file='spectrum.csv'):
        """
        Сохраняет спектр в CSV файл

        Args:
            output_file: имя выходного файла
        """
        if self.frequencies is None or self.spectrum is None:
            self.compute_fft()

        spectrum_df = pd.DataFrame({
            'Frequency_Hz': self.frequencies,
            'Amplitude': self.spectrum
        })

        spectrum_df.to_csv(output_file, index=False)
        print(f"\nСпектр сохранен в: {output_file}")

    def plot_spectrum(self, output_file='spectrum.png', max_freq_mhz=None):
        """
        Строит график амплитудного спектра

        Args:
            output_file: имя выходного файла
            max_freq_mhz: максимальная частота для отображения в МГц
        """
        if self.frequencies is None or self.spectrum is None:
            self.compute_fft()

        plt.figure(figsize=(14, 6))

        # Преобразуем частоты в МГц
        freq_mhz = self.frequencies / 1e6

        # Ограничиваем диапазон частот для отображения
        if max_freq_mhz is not None:
            mask = freq_mhz <= max_freq_mhz
            freq_plot = freq_mhz[mask]
            spectrum_plot = self.spectrum[mask]
        else:
            freq_plot = freq_mhz
            spectrum_plot = self.spectrum

        plt.plot(freq_plot, spectrum_plot, linewidth=0.8, color='darkred')
        plt.xlabel('Частота (МГц)', fontsize=12)
        plt.ylabel('Амплитуда', fontsize=12)
        plt.title('Амплитудный спектр Manchester-кодированного сигнала', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)

        # Находим пиковые частоты
        peak_indices = self._find_peaks(spectrum_plot, threshold=np.max(spectrum_plot) * 0.1)
        if len(peak_indices) > 0:
            peak_freqs = freq_plot[peak_indices]
            peak_amps = spectrum_plot[peak_indices]
            plt.plot(peak_freqs, peak_amps, 'ro', markersize=6, label='Пиковые частоты')

            # Подписываем топ-5 пиков
            top_peaks = np.argsort(peak_amps)[-5:]
            for idx in top_peaks:
                plt.annotate(f'{peak_freqs[idx]:.2f} МГц',
                           xy=(peak_freqs[idx], peak_amps[idx]),
                           xytext=(5, 5), textcoords='offset points',
                           fontsize=8, color='red')

        plt.legend()
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"График спектра сохранен: {output_file}")
        plt.close()

    def plot_spectrum_db(self, output_file='spectrum_db.png', max_freq_mhz=None):
        """
        Строит график спектра в децибелах

        Args:
            output_file: имя выходного файла
            max_freq_mhz: максимальная частота для отображения в МГц
        """
        if self.frequencies is None or self.spectrum is None:
            self.compute_fft()

        plt.figure(figsize=(14, 6))

        # Преобразуем в децибелы (20*log10)
        spectrum_db = 20 * np.log10(self.spectrum + 1e-10)  # добавляем малое число для избежания log(0)
        freq_mhz = self.frequencies / 1e6

        # Ограничиваем диапазон частот
        if max_freq_mhz is not None:
            mask = freq_mhz <= max_freq_mhz
            freq_plot = freq_mhz[mask]
            spectrum_db_plot = spectrum_db[mask]
        else:
            freq_plot = freq_mhz
            spectrum_db_plot = spectrum_db

        plt.plot(freq_plot, spectrum_db_plot, linewidth=0.8, color='darkblue')
        plt.xlabel('Частота (МГц)', fontsize=12)
        plt.ylabel('Амплитуда (дБ)', fontsize=12)
        plt.title('Амплитудный спектр в децибелах', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"График спектра (дБ) сохранен: {output_file}")
        plt.close()

    def plot_combined_spectrum(self, output_file='spectrum_combined.png'):
        """
        Строит комбинированный график: линейный и логарифмический спектр

        Args:
            output_file: имя выходного файла
        """
        if self.frequencies is None or self.spectrum is None:
            self.compute_fft()

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

        freq_mhz = self.frequencies / 1e6
        max_freq = 30  # МГц - ограничиваем для лучшей видимости

        mask = freq_mhz <= max_freq
        freq_plot = freq_mhz[mask]
        spectrum_plot = self.spectrum[mask]

        # График 1: Линейная шкала
        ax1.plot(freq_plot, spectrum_plot, linewidth=0.8, color='darkred')
        ax1.set_xlabel('Частота (МГц)', fontsize=11)
        ax1.set_ylabel('Амплитуда', fontsize=11)
        ax1.set_title('Амплитудный спектр (линейная шкала)', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)

        # Отмечаем основную частоту (битрейт)
        bit_rate_mhz = self.bit_rate / 1e6
        ax1.axvline(x=bit_rate_mhz, color='green', linestyle='--', alpha=0.7,
                    label=f'Битрейт: {bit_rate_mhz:.1f} МГц')
        ax1.legend()

        # График 2: Логарифмическая шкала (дБ)
        spectrum_db = 20 * np.log10(spectrum_plot + 1e-10)
        ax2.plot(freq_plot, spectrum_db, linewidth=0.8, color='darkblue')
        ax2.set_xlabel('Частота (МГц)', fontsize=11)
        ax2.set_ylabel('Амплитуда (дБ)', fontsize=11)
        ax2.set_title('Амплитудный спектр (логарифмическая шкала)', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.axvline(x=bit_rate_mhz, color='green', linestyle='--', alpha=0.7,
                    label=f'Битрейт: {bit_rate_mhz:.1f} МГц')
        ax2.legend()

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"Комбинированный график спектра сохранен: {output_file}")
        plt.close()

    def _find_peaks(self, data, threshold=None, min_distance=10):
        """
        Находит локальные максимумы (пики) в данных

        Args:
            data: массив данных
            threshold: минимальное значение для пика
            min_distance: минимальное расстояние между пиками

        Returns:
            массив индексов пиков
        """
        peaks = []
        for i in range(1, len(data) - 1):
            if data[i] > data[i-1] and data[i] > data[i+1]:
                if threshold is None or data[i] >= threshold:
                    peaks.append(i)

        # Фильтруем слишком близкие пики
        if len(peaks) > 0 and min_distance > 0:
            filtered_peaks = [peaks[0]]
            for peak in peaks[1:]:
                if peak - filtered_peaks[-1] >= min_distance:
                    filtered_peaks.append(peak)
            peaks = filtered_peaks

        return np.array(peaks)

    def analyze_spectral_characteristics(self):
        """Анализирует и выводит основные спектральные характеристики"""
        if self.frequencies is None or self.spectrum is None:
            self.compute_fft()

        # Находим пиковые частоты
        peak_indices = self._find_peaks(self.spectrum, threshold=np.max(self.spectrum) * 0.05)

        print("\n=== СПЕКТРАЛЬНЫЕ ХАРАКТЕРИСТИКИ ===")

        if len(peak_indices) > 0:
            # Сортируем пики по амплитуде
            sorted_peaks = peak_indices[np.argsort(self.spectrum[peak_indices])[::-1]]

            print(f"\nТоп-10 пиковых частот:")
            for i, idx in enumerate(sorted_peaks[:10], 1):
                freq_mhz = self.frequencies[idx] / 1e6
                amp = self.spectrum[idx]
                print(f"  {i}. {freq_mhz:7.3f} МГц - амплитуда: {amp:.6f}")

        # Вычисляем полосу пропускания (на уровне -3 дБ)
        max_amp = np.max(self.spectrum)
        threshold_3db = max_amp / np.sqrt(2)  # -3 дБ
        bandwidth_indices = self.spectrum >= threshold_3db

        if np.any(bandwidth_indices):
            bandwidth_freqs = self.frequencies[bandwidth_indices]
            bandwidth = (bandwidth_freqs[-1] - bandwidth_freqs[0]) / 1e6
            print(f"\nПолоса пропускания (-3 дБ): {bandwidth:.3f} МГц")
            print(f"  от {bandwidth_freqs[0]/1e6:.3f} до {bandwidth_freqs[-1]/1e6:.3f} МГц")

        # Средняя частота спектра
        mean_freq = np.sum(self.frequencies * self.spectrum) / np.sum(self.spectrum)
        print(f"\nСредняя частота спектра: {mean_freq/1e6:.3f} МГц")

        # Общая мощность сигнала (по теореме Парсеваля)
        total_power = np.sum(self.spectrum**2)
        print(f"Общая мощность сигнала: {total_power:.6f}")


def main():
    """Главная функция"""
    if len(sys.argv) < 2:
        print("Использование: python spectral_analyzer.py <signal.csv>")
        sys.exit(1)

    csv_file = sys.argv[1]

    print("=" * 70)
    print("Спектральный анализатор Manchester-кодированного сигнала")
    print("=" * 70)
    print()

    # Создаем анализатор
    analyzer = SpectralAnalyzer(csv_file, bit_rate=10e6)

    # Выполняем БПФ
    analyzer.compute_fft()

    # Анализируем характеристики
    analyzer.analyze_spectral_characteristics()

    # Сохраняем данные спектра
    print("\n=== СОХРАНЕНИЕ ДАННЫХ ===")
    analyzer.save_spectrum('spectrum.csv')

    # Строим графики
    print("\n=== ПОСТРОЕНИЕ ГРАФИКОВ ===")
    analyzer.plot_combined_spectrum()
    analyzer.plot_spectrum(max_freq_mhz=30)
    analyzer.plot_spectrum_db(max_freq_mhz=30)

    print("\nГотово!")


if __name__ == '__main__':
    main()
