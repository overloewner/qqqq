#!/usr/bin/env python3
"""
Главный скрипт программного комплекса для преобразования Ethernet пакетов
в Manchester-кодированный сигнал и спектрального анализа

Автоматизирует весь процесс:
1. Генерация Ethernet пакета (10 Mbit/s)
2. Manchester кодирование
3. Визуализация сигнала
4. Спектральный анализ (БПФ)
"""

import sys
import os
from packet_generator import EthernetPacketGenerator
from manchester_encoder import ManchesterEncoder
from signal_visualizer import SignalVisualizer
from spectral_analyzer import SpectralAnalyzer


def print_header(text):
    """Печатает заголовок"""
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70 + "\n")


def print_section(text):
    """Печатает раздел"""
    print("\n" + "-" * 70)
    print(text)
    print("-" * 70)


def main():
    """Главная функция программного комплекса"""

    print_header("ПРОГРАММНЫЙ КОМПЛЕКС")
    print_header("Преобразование Ethernet пакетов в Manchester-кодированный сигнал")
    print_header("и спектральный анализ методами ЦОС")

    # Выбор типа пакета
    print("\nДоступные типы тестовых пакетов:")
    print("  1. default     - стандартный тестовый пакет")
    print("  2. alternating - чередующийся паттерн (0xAA, 0x55)")
    print("  3. sequential  - последовательные данные")
    print("  4. custom      - кастомное сообщение")

    packet_types = ['default', 'alternating', 'sequential', 'custom']

    if len(sys.argv) > 1:
        choice = sys.argv[1]
        if choice in packet_types:
            packet_type = choice
        else:
            print(f"\nНеизвестный тип пакета: {choice}")
            print(f"Использую 'default'")
            packet_type = 'default'
    else:
        print("\nВведите номер типа пакета (1-4) или нажмите Enter для default: ", end='')
        try:
            choice = input().strip()
            if choice in ['1', '2', '3', '4']:
                packet_type = packet_types[int(choice) - 1]
            elif choice in packet_types:
                packet_type = choice
            else:
                packet_type = 'default'
        except:
            packet_type = 'default'

    print(f"\nВыбран тип пакета: {packet_type}")

    # Создаем директорию для результатов
    results_dir = f'results_{packet_type}'
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
    print(f"Результаты будут сохранены в: {results_dir}/")

    # ========================================================================
    # ШАГ 1: Генерация Ethernet пакета
    # ========================================================================
    print_section("ШАГ 1: Генерация Ethernet пакета (10 Mbit/s)")

    generator = EthernetPacketGenerator()
    packet = generator.create_test_packet(packet_type)

    print(f"Размер пакета: {len(packet)} байт")
    print("\nHex dump пакета:")
    print(generator.packet_to_hex_dump(packet))

    # Сохраняем пакет
    packet_file = os.path.join(results_dir, 'ethernet_packet.bin')
    with open(packet_file, 'wb') as f:
        f.write(packet)
    print(f"\n✓ Пакет сохранен: {packet_file}")

    # ========================================================================
    # ШАГ 2: Manchester кодирование
    # ========================================================================
    print_section("ШАГ 2: Manchester кодирование сигнала")

    encoder = ManchesterEncoder(bit_rate=10e6, samples_per_bit=10)

    # Получаем статистику
    stats = encoder.get_stats(packet)
    print("Параметры кодирования:")
    print(f"  Байт данных: {stats['bytes']}")
    print(f"  Бит данных: {stats['bits']}")
    print(f"  Отсчетов сигнала: {stats['samples']}")
    print(f"  Скорость передачи: {stats['bit_rate_Mbps']:.1f} Мбит/с")
    print(f"  Частота дискретизации: {stats['sample_rate_MHz']:.1f} МГц")
    print(f"  Длительность сигнала: {stats['duration_us']:.2f} мкс")

    # Кодируем
    signal, time_array = encoder.encode(packet)

    # Сохраняем сигнал
    signal_file = os.path.join(results_dir, 'manchester_signal.csv')
    encoder.save_to_csv(signal, time_array, signal_file)
    print(f"\n✓ Manchester сигнал сохранен: {signal_file}")

    # ========================================================================
    # ШАГ 3: Визуализация сигнала
    # ========================================================================
    print_section("ШАГ 3: Визуализация Manchester сигнала")

    visualizer = SignalVisualizer(signal_file)

    # Статистика сигнала
    signal_stats = visualizer.get_signal_stats()
    print("Статистика сигнала:")
    print(f"  Количество отсчетов: {signal_stats['samples']}")
    print(f"  Длительность: {signal_stats['duration_us']:.2f} мкс")
    print(f"  Частота дискретизации: {signal_stats['sample_rate_MHz']:.2f} МГц")
    print(f"  Диапазон амплитуд: {signal_stats['min_amplitude']:.2f} - {signal_stats['max_amplitude']:.2f}")

    # Строим графики
    print("\nПостроение графиков сигнала...")
    visualizer.plot_combined(os.path.join(results_dir, 'signal_combined.png'))
    visualizer.plot_full_signal(os.path.join(results_dir, 'signal_full.png'))
    visualizer.plot_zoomed_signal(os.path.join(results_dir, 'signal_zoomed.png'))
    print("✓ Графики сигнала построены")

    # ========================================================================
    # ШАГ 4: Спектральный анализ (БПФ)
    # ========================================================================
    print_section("ШАГ 4: Спектральный анализ (БПФ)")

    analyzer = SpectralAnalyzer(signal_file, bit_rate=10e6)

    # Выполняем БПФ
    frequencies, spectrum = analyzer.compute_fft()

    # Анализируем характеристики
    analyzer.analyze_spectral_characteristics()

    # Сохраняем спектр
    print("\nСохранение данных спектра...")
    spectrum_file = os.path.join(results_dir, 'spectrum.csv')
    analyzer.save_spectrum(spectrum_file)

    # Строим графики спектра
    print("\nПостроение графиков спектра...")
    analyzer.plot_combined_spectrum(os.path.join(results_dir, 'spectrum_combined.png'))
    analyzer.plot_spectrum(os.path.join(results_dir, 'spectrum_linear.png'), max_freq_mhz=30)
    analyzer.plot_spectrum_db(os.path.join(results_dir, 'spectrum_db.png'), max_freq_mhz=30)
    print("✓ Графики спектра построены")

    # ========================================================================
    # Итоговая информация
    # ========================================================================
    print_header("АНАЛИЗ ЗАВЕРШЕН")

    print("Результаты сохранены в директории:", results_dir)
    print("\nСгенерированные файлы:")
    print(f"  1. {packet_file} - бинарный файл Ethernet пакета")
    print(f"  2. {signal_file} - CSV с Manchester сигналом")
    print(f"  3. {spectrum_file} - CSV со спектром")
    print(f"  4. signal_combined.png - комбинированный график сигнала")
    print(f"  5. signal_full.png - полный график сигнала")
    print(f"  6. signal_zoomed.png - увеличенный график сигнала")
    print(f"  7. spectrum_combined.png - комбинированный график спектра")
    print(f"  8. spectrum_linear.png - линейный спектр")
    print(f"  9. spectrum_db.png - логарифмический спектр (дБ)")

    print("\n" + "=" * 70)
    print("Программа завершена успешно!".center(70))
    print("=" * 70 + "\n")


if __name__ == '__main__':
    main()
