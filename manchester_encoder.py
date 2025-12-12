#!/usr/bin/env python3
"""
Manchester кодировщик для Ethernet пакетов

Преобразует бинарные данные пакета в Manchester-кодированный сигнал
Manchester encoding: 0 -> 01 (переход с низкого на высокий)
                     1 -> 10 (переход с высокого на низкий)
"""

import numpy as np
import sys


class ManchesterEncoder:
    """Класс для Manchester кодирования"""

    def __init__(self, bit_rate=10e6, samples_per_bit=10):
        """
        Инициализация кодировщика

        Args:
            bit_rate: скорость передачи данных в бит/с (10 Mbit/s = 10e6)
            samples_per_bit: количество отсчетов на один бит
        """
        self.bit_rate = bit_rate
        self.samples_per_bit = samples_per_bit
        self.sample_rate = bit_rate * samples_per_bit  # Частота дискретизации
        self.time_per_sample = 1.0 / self.sample_rate  # Время между отсчетами

    def encode(self, data):
        """
        Кодирует данные в Manchester код

        Args:
            data: байты для кодирования

        Returns:
            tuple: (signal, time_array)
                signal: массив значений сигнала (0 или 1)
                time_array: массив временных меток в секундах
        """
        signal = []

        for byte in data:
            # Обрабатываем каждый бит байта (от старшего к младшему)
            for bit_position in range(7, -1, -1):
                bit = (byte >> bit_position) & 1

                # Manchester кодирование
                if bit == 0:
                    # 0 кодируется как переход 0->1 (низкий-высокий)
                    half_bit = self.samples_per_bit // 2
                    signal.extend([0] * half_bit)  # Первая половина бита - низкий уровень
                    signal.extend([1] * half_bit)  # Вторая половина бита - высокий уровень
                else:
                    # 1 кодируется как переход 1->0 (высокий-низкий)
                    half_bit = self.samples_per_bit // 2
                    signal.extend([1] * half_bit)  # Первая половина бита - высокий уровень
                    signal.extend([0] * half_bit)  # Вторая половина бита - низкий уровень

        # Создаем массив временных меток
        signal = np.array(signal)
        time_array = np.arange(len(signal)) * self.time_per_sample

        return signal, time_array

    def encode_with_voltage(self, data, low_voltage=-1.0, high_voltage=1.0):
        """
        Кодирует данные в Manchester код с заданными уровнями напряжения

        Args:
            data: байты для кодирования
            low_voltage: напряжение для логического нуля
            high_voltage: напряжение для логической единицы

        Returns:
            tuple: (signal, time_array)
        """
        signal, time_array = self.encode(data)

        # Преобразуем логические уровни в напряжения
        voltage_signal = np.where(signal == 0, low_voltage, high_voltage)

        return voltage_signal, time_array

    def save_to_csv(self, signal, time_array, filename='manchester_signal.csv'):
        """
        Сохраняет сигнал в CSV файл

        Args:
            signal: массив значений сигнала
            time_array: массив временных меток
            filename: имя выходного файла
        """
        import csv

        with open(filename, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Time', 'Amplitude'])

            for time, amplitude in zip(time_array, signal):
                writer.writerow([time, amplitude])

        print(f"Manchester сигнал сохранен в: {filename}")
        print(f"Количество отсчетов: {len(signal)}")
        print(f"Длительность сигнала: {time_array[-1]:.9f} секунд")
        print(f"Частота дискретизации: {self.sample_rate/1e6:.1f} МГц")

    def get_stats(self, data):
        """Возвращает статистику о кодируемых данных"""
        num_bytes = len(data)
        num_bits = num_bytes * 8
        num_samples = num_bits * self.samples_per_bit
        duration = num_samples * self.time_per_sample

        return {
            'bytes': num_bytes,
            'bits': num_bits,
            'samples': num_samples,
            'duration_sec': duration,
            'duration_ms': duration * 1000,
            'duration_us': duration * 1e6,
            'sample_rate_MHz': self.sample_rate / 1e6,
            'bit_rate_Mbps': self.bit_rate / 1e6
        }


def main():
    """Главная функция для тестирования кодировщика"""

    if len(sys.argv) < 2:
        print("Использование: python manchester_encoder.py <packet_file.bin> [output.csv]")
        print("Или используйте 'test' для тестового режима")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'manchester_signal.csv'

    # Создаем кодировщик для 10 Mbit/s Ethernet
    encoder = ManchesterEncoder(bit_rate=10e6, samples_per_bit=10)

    if input_file == 'test':
        # Тестовый режим
        print("=== ТЕСТОВЫЙ РЕЖИМ ===")
        test_data = bytes([0xAA, 0x55, 0xFF, 0x00, 0x0F, 0xF0])
        print(f"Тестовые данные (hex): {test_data.hex().upper()}")
        print(f"Тестовые данные (bin): {' '.join(format(b, '08b') for b in test_data)}")
    else:
        # Читаем пакет из файла
        print(f"Чтение пакета из: {input_file}")
        with open(input_file, 'rb') as f:
            test_data = f.read()
        print(f"Размер пакета: {len(test_data)} байт")

    # Получаем статистику
    stats = encoder.get_stats(test_data)
    print("\n=== СТАТИСТИКА ===")
    print(f"Байт данных: {stats['bytes']}")
    print(f"Бит данных: {stats['bits']}")
    print(f"Отсчетов сигнала: {stats['samples']}")
    print(f"Скорость передачи: {stats['bit_rate_Mbps']:.1f} Мбит/с")
    print(f"Частота дискретизации: {stats['sample_rate_MHz']:.1f} МГц")
    print(f"Длительность сигнала: {stats['duration_us']:.2f} мкс")

    # Кодируем данные
    print("\n=== КОДИРОВАНИЕ ===")
    signal, time_array = encoder.encode(test_data)

    # Сохраняем в CSV
    encoder.save_to_csv(signal, time_array, output_file)

    print("\nГотово!")


if __name__ == '__main__':
    main()
