#!/usr/bin/env python3
"""
Генератор Ethernet пакетов для 10 Mbit/s

Создает кастомные Ethernet пакеты с различными данными
для анализа и преобразования в Manchester-кодированный сигнал
"""

import struct
import binascii


class EthernetPacketGenerator:
    """Класс для генерации Ethernet пакетов"""

    # Константы для 10BASE-T
    PREAMBLE = bytes([0x55] * 7)  # 7 байт преамбулы
    SFD = bytes([0xD5])  # Start Frame Delimiter

    def __init__(self):
        self.packet_data = bytearray()

    def create_packet(self, dest_mac, src_mac, eth_type, payload):
        """
        Создает Ethernet пакет

        Args:
            dest_mac: MAC адрес назначения (строка вида 'AA:BB:CC:DD:EE:FF')
            src_mac: MAC адрес источника (строка вида 'AA:BB:CC:DD:EE:FF')
            eth_type: EtherType (0x0800 для IPv4, 0x0806 для ARP и т.д.)
            payload: Полезная нагрузка (bytes или строка)

        Returns:
            bytes: Полный Ethernet пакет с преамбулой
        """
        packet = bytearray()

        # Преамбула и SFD (для 10BASE-T)
        packet.extend(self.PREAMBLE)
        packet.extend(self.SFD)

        # MAC адрес назначения (6 байт)
        packet.extend(self._parse_mac(dest_mac))

        # MAC адрес источника (6 байт)
        packet.extend(self._parse_mac(src_mac))

        # EtherType (2 байта)
        packet.extend(struct.pack('>H', eth_type))

        # Payload
        if isinstance(payload, str):
            payload = payload.encode('utf-8')
        packet.extend(payload)

        # Padding до минимального размера (46 байт payload минимум)
        min_payload_size = 46
        current_payload_size = len(payload)
        if current_payload_size < min_payload_size:
            packet.extend(bytes(min_payload_size - current_payload_size))

        # FCS (Frame Check Sequence) - CRC32
        # Для упрощения используем упрощенный вариант
        fcs = self._calculate_crc32(packet[8:])  # CRC считается без преамбулы и SFD
        packet.extend(struct.pack('<I', fcs))

        return bytes(packet)

    def _parse_mac(self, mac_str):
        """Преобразует MAC адрес из строки в байты"""
        return bytes.fromhex(mac_str.replace(':', '').replace('-', ''))

    def _calculate_crc32(self, data):
        """Вычисляет CRC32 для данных"""
        return binascii.crc32(data) & 0xFFFFFFFF

    def create_test_packet(self, test_type='default'):
        """
        Создает тестовый пакет различных типов

        Args:
            test_type: тип тестового пакета
                - 'default': стандартный тестовый пакет
                - 'alternating': чередующийся паттерн (0xAA, 0x55)
                - 'sequential': последовательные данные
                - 'custom': кастомное сообщение
        """
        if test_type == 'alternating':
            # Чередующийся паттерн для четкого сигнала
            payload = bytes([0xAA, 0x55] * 20)
            return self.create_packet(
                dest_mac='FF:FF:FF:FF:FF:FF',
                src_mac='AA:BB:CC:DD:EE:FF',
                eth_type=0x0800,
                payload=payload
            )

        elif test_type == 'sequential':
            # Последовательные данные
            payload = bytes(range(0, 46))
            return self.create_packet(
                dest_mac='11:22:33:44:55:66',
                src_mac='AA:BB:CC:DD:EE:FF',
                eth_type=0x0800,
                payload=payload
            )

        elif test_type == 'custom':
            # Кастомное сообщение
            message = "Ethernet 10BASE-T Manchester Encoding Test"
            return self.create_packet(
                dest_mac='12:34:56:78:9A:BC',
                src_mac='DE:AD:BE:EF:CA:FE',
                eth_type=0x0800,
                payload=message
            )

        else:  # default
            # Стандартный тестовый пакет
            payload = b"Test packet for Manchester encoding and FFT analysis"
            return self.create_packet(
                dest_mac='00:11:22:33:44:55',
                src_mac='AA:BB:CC:DD:EE:FF',
                eth_type=0x0800,
                payload=payload
            )

    def packet_to_hex_dump(self, packet):
        """Преобразует пакет в hex dump для отображения"""
        hex_lines = []
        for i in range(0, len(packet), 16):
            chunk = packet[i:i+16]
            hex_str = ' '.join(f'{b:02X}' for b in chunk)
            ascii_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            hex_lines.append(f'{i:04X}  {hex_str:<48}  {ascii_str}')
        return '\n'.join(hex_lines)


def main():
    """Главная функция для тестирования генератора"""
    generator = EthernetPacketGenerator()

    print("=" * 70)
    print("Генератор Ethernet пакетов (10 Mbit/s)")
    print("=" * 70)
    print()

    # Создаем различные типы тестовых пакетов
    test_types = ['default', 'alternating', 'sequential', 'custom']

    for test_type in test_types:
        print(f"\n--- Тип пакета: {test_type.upper()} ---")
        packet = generator.create_test_packet(test_type)

        print(f"Размер пакета: {len(packet)} байт")
        print("\nHex dump:")
        print(generator.packet_to_hex_dump(packet))

        # Сохраняем пакет в файл
        filename = f'packet_{test_type}.bin'
        with open(filename, 'wb') as f:
            f.write(packet)
        print(f"\nПакет сохранен в: {filename}")
        print("-" * 70)


if __name__ == '__main__':
    main()
