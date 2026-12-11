"""Тесты перевода команд в машинный код."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.asm_parser import parse_line, parse_program
from src.assembler import main
from src.encoder import encode, encode_program, format_bytes
from tests.spec_data import SPEC_TESTS


class EncoderTest(unittest.TestCase):
    """Машинный код совпадает с тестами спецификации УВМ."""

    def test_spec_bytes(self) -> None:
        """Каждая команда даёт байты из спецификации."""
        for text, _, expected in SPEC_TESTS:
            with self.subTest(text=text):
                self.assertEqual(encode(parse_line(text, 1)), expected)

    def test_format_bytes(self) -> None:
        """Формат вывода совпадает с записью спецификации."""
        self.assertEqual(format_bytes(SPEC_TESTS[0][2]),
                         "0xA9, 0x65, 0x02, 0x00, 0x00, 0x00")

    def test_program_is_concatenation(self) -> None:
        """Машинный код программы — команды подряд по 6 байт."""
        program = parse_program("\n".join(t for t, _, _ in SPEC_TESTS))
        expected = b"".join(code for _, _, code in SPEC_TESTS)
        self.assertEqual(encode_program(program), expected)

    def test_maximal_fields(self) -> None:
        """Наибольшие значения полей не задевают соседние поля."""
        code = encode(parse_line("ld r63, [1073741823]", 1))
        self.assertEqual(code, bytes([0xCE, 0xFF, 0xFF, 0xFF,
                                      0xFF, 0x0F]))


class AssemblerCliTest(unittest.TestCase):
    """Запуск ассемблера из командной строки."""

    def run_assembler(self, source: str, *extra: str) -> tuple:
        """Ассемблирует текст и возвращает код, вывод и байты."""
        with tempfile.TemporaryDirectory() as folder:
            source_path = Path(folder) / "p.asm"
            output_path = Path(folder) / "out" / "p.bin"
            source_path.write_text(source, encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = main(["-i", str(source_path),
                             "-o", str(output_path), *extra])
            data = output_path.read_bytes() if output_path.exists() \
                else None
        return code, out.getvalue(), data

    def test_spec_file(self) -> None:
        """Файл с тестами спецификации даёт все байты спецификации."""
        text = Path("programs/spec_tests.asm").read_text(encoding="utf-8")
        code, out, data = self.run_assembler(text, "-t")
        self.assertEqual(code, 0)
        self.assertEqual(data, b"".join(c for _, _, c in SPEC_TESTS))
        self.assertIn("0xCE, 0xC2, 0x69, 0x00, 0x00, 0x00", out)
        self.assertIn("Ассемблировано команд: 4", out)

    def test_spec_file_default_test_mode(self) -> None:
        """Обычный «-t» выводит поля и байты каждой команды."""
        text = Path("programs/spec_tests.asm").read_text(encoding="utf-8")
        code, out, _ = self.run_assembler(text, "-t")
        self.assertEqual(code, 0)
        for _, fields, data in SPEC_TESTS:
            described = ", ".join(f"{k}={v}" for k, v in fields.items())
            self.assertIn(f"Тест ({described}):", out)
            self.assertIn(format_bytes(data), out)

    def test_spec_file_fields(self) -> None:
        """Этап 1: режим «-t fields» даёт поля и значения спецификации."""
        text = Path("programs/spec_tests.asm").read_text(encoding="utf-8")
        code, out, _ = self.run_assembler(text, "-t", "fields")
        self.assertEqual(code, 0)
        expected = Path("programs/spec_expected_fields.txt").read_text(
            encoding="utf-8").splitlines()
        actual = [line.split(maxsplit=2)[2] for line in out.splitlines()
                  if line.strip()[:1].isdigit()]
        self.assertEqual(actual, expected)
        self.assertNotIn("0x", out)

    def test_spec_file_bytes(self) -> None:
        """Этап 2: режим «-t bytes» даёт байты спецификации."""
        text = Path("programs/spec_tests.asm").read_text(encoding="utf-8")
        code, out, _ = self.run_assembler(text, "-t", "bytes")
        self.assertEqual(code, 0)
        expected = Path("programs/spec_expected_bytes.txt").read_text(
            encoding="utf-8").splitlines()
        actual = [line.split(maxsplit=2)[2] for line in out.splitlines()
                  if line.strip()[:1].isdigit()]
        self.assertEqual(actual, expected)
        self.assertNotIn("A=", out)

    def test_error_writes_nothing(self) -> None:
        """При ошибке двоичный файл не создаётся."""
        code, _, data = self.run_assembler("ldc r1, 5000")
        self.assertEqual(code, 1)
        self.assertIsNone(data)


if __name__ == "__main__":
    unittest.main()
