"""Тесты тестовой задачи и примеров этапа 5."""

import unittest

from tests.helpers import run_file

NUMBER = 144
VECTOR_LENGTH = 10
SOURCE_ADDRESS = 100
RESULT_ADDRESS = 200

PROGRAMS = {
    "task_neq_144.asm": [10, 144, 0, 143, 145, 144, 1023, 288, 72, 144],
    "example_1_sensors.asm": [144, 144, 150, 144, 139, 144, 144, 160,
                              144, 120],
    "example_2_all_equal.asm": [144] * VECTOR_LENGTH,
    "example_3_boundaries.asm": [0, 1, 143, 145, 1023, 1022, 288, 14,
                                 44, 441],
}


def window(data: list[int], start: int) -> list[int]:
    """Возвращает вектор длины 10 из памяти, начиная с адреса."""
    return data[start:start + VECTOR_LENGTH]


class TaskTest(unittest.TestCase):
    """Поэлементное «!=» над вектором длины 10 и числом 144."""

    def test_programs(self) -> None:
        """Дамп памяти соответствует условию задачи."""
        for name, vector in PROGRAMS.items():
            with self.subTest(program=name):
                memory = run_file(name)
                self.assertEqual(window(memory.data, SOURCE_ADDRESS),
                                 vector)
                self.assertEqual(window(memory.data, RESULT_ADDRESS),
                                 [int(item != NUMBER) for item in vector])

    def test_special_cases(self) -> None:
        """Все равны 144 — нули; ни одного 144 — единицы."""
        equal = run_file("example_2_all_equal.asm").data
        different = run_file("example_3_boundaries.asm").data
        self.assertEqual(set(window(equal, RESULT_ADDRESS)), {0})
        self.assertEqual(set(window(different, RESULT_ADDRESS)), {1})

    def test_memory_outside_untouched(self) -> None:
        """Программа не пишет за пределы двух векторов."""
        data = run_file("task_neq_144.asm").data
        used = set(range(SOURCE_ADDRESS, SOURCE_ADDRESS + VECTOR_LENGTH))
        used |= set(range(RESULT_ADDRESS, RESULT_ADDRESS + VECTOR_LENGTH))
        self.assertFalse(any(value for address, value in enumerate(data)
                             if address not in used))


if __name__ == "__main__":
    unittest.main()
