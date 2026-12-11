"""Тесты операции «!=» арифметико-логического устройства."""

import unittest

from tests.helpers import run_file, run_source

PAIRS = [(5, 5), (5, 7), (0, 0), (1023, 0), (144, 144), (144, 143),
         (0, 1), (512, 512)]


class NotEqualTest(unittest.TestCase):
    """Команда neq rC, rD, rB: rC ← (rD != rB)."""

    def test_not_equal(self) -> None:
        """Разные значения дают 1."""
        memory = run_source("ldc r1, 3\nldc r2, 4\nneq r3, r1, r2")
        self.assertEqual(memory.registers[3], 1)

    def test_equal(self) -> None:
        """Равные значения дают 0."""
        memory = run_source("ldc r1, 9\nldc r2, 9\nldc r3, 7\n"
                            "neq r3, r1, r2")
        self.assertEqual(memory.registers[3], 0)

    def test_operand_fields(self) -> None:
        """Первый операнд — поле D, второй — B, результат — C."""
        memory = run_source("ldc r36, 1\nldc r56, 1\nneq r24, r36, r56")
        self.assertEqual(memory.registers[24], 0)

    def test_result_in_operand_register(self) -> None:
        """Результат можно записать в регистр операнда."""
        memory = run_source("ldc r1, 2\nldc r2, 5\nneq r1, r1, r2")
        self.assertEqual(memory.registers[1], 1)

    def test_program_results_in_memory(self) -> None:
        """Тестовая программа сохраняет операнды и результаты."""
        memory = run_file("neq_test.asm")
        operands = [value for pair in PAIRS for value in pair]
        self.assertEqual(memory.data[400:416], operands)
        self.assertEqual(memory.data[500:508],
                         [int(x != y) for x, y in PAIRS])


if __name__ == "__main__":
    unittest.main()
