"""Тесты разбора языка ассемблера в промежуточное представление."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.asm_parser import parse_line, parse_program
from src.assembler import main
from src.errors import AssemblerError
from tests.spec_data import SPEC_TESTS


class SpecificationTest(unittest.TestCase):
    """Поля команд совпадают с тестами спецификации УВМ."""

    def test_spec_fields(self) -> None:
        """Каждая команда даёт поля и значения из спецификации."""
        for text, expected, _ in SPEC_TESTS:
            with self.subTest(text=text):
                instruction = parse_line(text, 1)
                self.assertEqual(dict(instruction.fields()), expected)

    def test_spec_program_file(self) -> None:
        """Файл programs/spec_tests.asm содержит все тесты."""
        with open("programs/spec_tests.asm", encoding="utf-8") as file:
            program = parse_program(file.read())
        self.assertEqual([dict(item.fields()) for item in program],
                         [expected for _, expected, _ in SPEC_TESTS])

    def test_describe_format(self) -> None:
        """Формат вывода совпадает с записью теста спецификации."""
        instruction = parse_line("ldc r37, 9", 1)
        self.assertEqual(instruction.describe(), "A=169, B=37, C=9")


class SyntaxTest(unittest.TestCase):
    """Варианты записи команд."""

    def test_comments_and_blank_lines(self) -> None:
        """Пустые строки и комментарии пропускаются."""
        program = parse_program("; комментарий\n\n  ldc r1, 2 ; c\n")
        self.assertEqual(len(program), 1)
        self.assertEqual(program[0].line, 3)

    def test_case_and_spaces(self) -> None:
        """Регистр букв и пробелы вокруг операндов не важны."""
        first = parse_line("LDC R5,7", 1)
        second = parse_line("ldc   r5 ,   7", 1)
        self.assertEqual(first.fields(), second.fields())

    def test_hex_numbers(self) -> None:
        """Числа записываются и в шестнадцатеричной системе."""
        self.assertEqual(parse_line("ld r1, [0x1A7]", 1).operands["C"],
                         423)

    def test_store_without_offset(self) -> None:
        """Запись без смещения означает смещение 0."""
        self.assertEqual(parse_line("st [r3], r4", 1).operands,
                         {"B": 4, "C": 0, "D": 3})

    def test_field_limits(self) -> None:
        """Наибольшие значения полей допустимы."""
        cases = {"ldc r63, 1023": "C", "ld r0, [1073741823]": "C",
                 "st [r63 + 127], r0": "C", "neq r63, r63, r63": "B"}
        for text, name in cases.items():
            with self.subTest(text=text):
                self.assertIn(name, parse_line(text, 1).operands)


class ErrorTest(unittest.TestCase):
    """Сообщения об ошибках в тексте программы."""

    def error(self, text: str) -> AssemblerError:
        """Разбирает ошибочный текст и возвращает исключение."""
        with self.assertRaises(AssemblerError) as context:
            parse_program(text)
        return context.exception

    def test_unknown_command(self) -> None:
        """Неизвестная мнемоника."""
        error = self.error("\nmov r1, r2")
        self.assertEqual(error.line, 2)
        self.assertIn("неизвестная команда 'mov'", error.message)

    def test_bad_operands(self) -> None:
        """Неверная запись операндов с подсказкой синтаксиса."""
        for text in ("ldc 5, r1", "ld r1, 423", "st r1, [r2]",
                     "neq r1, r2", "ldc r1, -5", "ldc r1"):
            with self.subTest(text=text):
                self.assertIn("ожидается", self.error(text).message)

    def test_out_of_range(self) -> None:
        """Значение не помещается в поле."""
        for text in ("ldc r64, 1", "ldc r1, 1024", "st [r1 + 128], r2",
                     "ld r1, [1073741824]", "neq r1, r2, r64"):
            with self.subTest(text=text):
                self.assertIn("не помещается", self.error(text).message)


class TestModeTest(unittest.TestCase):
    """Режим тестирования выводит поля и значения команд."""

    def test_spec_file_fields(self) -> None:
        """Вывод для spec_tests.asm совпадает с тестами спецификации."""
        with tempfile.TemporaryDirectory() as folder:
            out = io.StringIO()
            with redirect_stdout(out):
                code = main(["-i", "programs/spec_tests.asm",
                             "-o", str(Path(folder) / "p.bin"),
                             "-t", "fields"])
        self.assertEqual(code, 0)
        expected = Path("programs/spec_expected_fields.txt").read_text(
            encoding="utf-8").splitlines()
        actual = [line.split(maxsplit=2)[2]
                  for line in out.getvalue().splitlines()
                  if line.strip()[:1].isdigit()]
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
