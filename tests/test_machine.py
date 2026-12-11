"""Тесты модели памяти и выполнения команд загрузки, чтения, записи."""

import unittest

from src.errors import MachineError
from src.memory import DATA_MEMORY_SIZE, REGISTER_COUNT, Memory
from tests.helpers import run_file, run_source

SOURCE = [17, 4, 250, 0, 144, 1023, 73, 512, 8, 99]


class MemoryTest(unittest.TestCase):
    """Модель памяти УВМ."""

    def test_separate_memories(self) -> None:
        """Память команд и память данных разделены."""
        memory = Memory(bytes(6))
        self.assertEqual(memory.code, bytes(6))
        self.assertEqual(memory.data, [0] * DATA_MEMORY_SIZE)
        self.assertEqual(memory.registers, [0] * REGISTER_COUNT)

    def test_partial_instruction(self) -> None:
        """Код, не кратный 6 байтам, не загружается."""
        with self.assertRaises(MachineError):
            Memory(bytes(7))

    def test_address_check(self) -> None:
        """Адреса вне памяти данных недопустимы."""
        memory = Memory(b"")
        for address in (-1, DATA_MEMORY_SIZE):
            with self.subTest(address=address):
                with self.assertRaises(MachineError):
                    memory.store(address, 1)


class CommandTest(unittest.TestCase):
    """Выполнение команд ldc, ld, st."""

    def test_load_constant(self) -> None:
        """ldc записывает константу в регистр."""
        memory = run_source("ldc r37, 9\nldc r63, 1023")
        self.assertEqual(memory.registers[37], 9)
        self.assertEqual(memory.registers[63], 1023)

    def test_store_with_offset(self) -> None:
        """st пишет по адресу «регистр D + смещение C»."""
        memory = run_source("ldc r1, 300\nldc r2, 7\nst [r1 + 5], r2")
        self.assertEqual(memory.data[305], 7)

    def test_load_from_memory(self) -> None:
        """ld читает значение по адресу из поля C."""
        memory = run_source("ldc r1, 42\nldc r0, 0\nst [r0 + 10], r1\n"
                            "ld r5, [10]")
        self.assertEqual(memory.registers[5], 42)

    def test_store_out_of_memory(self) -> None:
        """Запись за пределы памяти данных — ошибка с номером команды."""
        with self.assertRaises(MachineError) as context:
            run_source("ldc r1, 1023\nldc r2, 1023\nldc r3, 1023\n"
                       "ldc r4, 1023\nst [r1 + 127], r1\nld r0, [4096]")
        self.assertIn("команда 5", str(context.exception))

    def test_copy_array(self) -> None:
        """Программа копирования массива: копия равна исходнику."""
        memory = run_file("copy_array.asm")
        self.assertEqual(memory.data[100:110], SOURCE)
        self.assertEqual(memory.data[200:210], SOURCE)


if __name__ == "__main__":
    unittest.main()
