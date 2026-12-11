"""Тесты дампа памяти и запуска интерпретатора."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from src.assembler import main as assemble
from src.dump import parse_range
from src.errors import MachineError
from src.interpreter import main
from tests.helpers import PROGRAMS


def launch(*argv: str) -> tuple[int, str, str]:
    """Запускает интерпретатор и перехватывает вывод."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class RangeTest(unittest.TestCase):
    """Разбор диапазона адресов дампа."""

    def test_valid(self) -> None:
        """Диапазон включает обе границы, разделитель - или :."""
        self.assertEqual(parse_range("100-102", 4096), range(100, 103))
        self.assertEqual(parse_range("5:5", 4096), range(5, 6))

    def test_invalid(self) -> None:
        """Неверная запись, обратный порядок, выход за память."""
        for text in ("abc", "10", "10-5", "0-4096", "-1-3"):
            with self.subTest(text=text):
                with self.assertRaises(MachineError):
                    parse_range(text, 4096)


class InterpreterCliTest(unittest.TestCase):
    """Запуск интерпретатора на двоичном файле."""

    def setUp(self) -> None:
        """Создаёт временный каталог с программой копирования."""
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name)
        with redirect_stdout(io.StringIO()):
            assemble(["-i", str(PROGRAMS / "copy_array.asm"),
                      "-o", str(self.path / "copy.bin")])

    def tearDown(self) -> None:
        """Удаляет временный каталог."""
        self.folder.cleanup()

    def test_dump_csv(self) -> None:
        """Дамп в CSV содержит заголовок и строки адрес, значение."""
        dump = self.path / "dump.csv"
        code, out, _ = launch("-i", str(self.path / "copy.bin"),
                              "-d", str(dump), "-r", "200-202")
        self.assertEqual(code, 0)
        self.assertIn("Выполнено команд: 42", out)
        self.assertNotIn(b"\r", dump.read_bytes())
        self.assertEqual(dump.read_text(encoding="utf-8").splitlines(),
                         ["address,value", "200,17", "201,4", "202,250"])

    def test_errors(self) -> None:
        """Нет файла программы, неверный диапазон — код 1."""
        dump = str(self.path / "dump.csv")
        cases = (("-i", str(self.path / "нет.bin"), "-r", "0-1"),
                 ("-i", str(self.path / "copy.bin"), "-r", "9-1"))
        for args in cases:
            with self.subTest(args=args):
                code, _, err = launch(*args, "-d", dump)
                self.assertEqual(code, 1)
                self.assertIn("Ошибка", err)


if __name__ == "__main__":
    unittest.main()
