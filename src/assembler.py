"""Ассемблер УВМ: интерфейс командной строки.

Текст программы переводится в промежуточное представление, затем
в машинный код, который записывается в двоичный файл. На экран
выводится число ассемблированных команд.

Режим тестирования (ключ ``-t``) выводит каждую команду так же, как
записан тест в спецификации УВМ:

* ``-t`` (или ``-t all``) — поля и значения команды и её байты:
  ``Тест (A=169, B=37, C=9): 0xA9, 0x65, 0x02, 0x00, 0x00, 0x00``;
* ``-t fields`` — только поля и значения (внутреннее представление,
  этап 1): ``A=169, B=37, C=9``;
* ``-t bytes`` — только машинный код в байтовом формате (этап 2):
  ``0xA9, 0x65, 0x02, 0x00, 0x00, 0x00``.
"""

import argparse
import sys
from pathlib import Path

from src.asm_parser import parse_program
from src.encoder import encode, encode_program, format_bytes
from src.errors import AssemblerError
from src.isa import Instruction

EXIT_SUCCESS = 0
EXIT_FAILURE = 1

TEST_ALL = "all"
TEST_FIELDS = "fields"
TEST_BYTES = "bytes"


def build_argument_parser() -> argparse.ArgumentParser:
    """Создаёт описание параметров командной строки ассемблера."""
    parser = argparse.ArgumentParser(
        prog="run.sh assemble",
        description="Ассемблер учебной виртуальной машины.")
    parser.add_argument("-i", "--input", required=True, type=Path,
                        metavar="ФАЙЛ.asm",
                        help="исходный файл с текстом программы")
    parser.add_argument("-o", "--output", required=True, type=Path,
                        metavar="ФАЙЛ.bin",
                        help="двоичный файл-результат")
    parser.add_argument("-t", "--test", nargs="?", const=TEST_ALL,
                        choices=(TEST_ALL, TEST_FIELDS, TEST_BYTES),
                        help="режим тестирования: all — поля и байты "
                             "(по умолчанию), fields — только поля "
                             "и значения, bytes — только байты")
    return parser


def print_fields(program: list[Instruction]) -> None:
    """Печатает поля и значения каждой команды, как в спецификации."""
    for index, instruction in enumerate(program):
        print(f"{index:4}: {instruction.spec.mnemonic:<4} "
              f"{instruction.describe()}")


def print_test(program: list[Instruction]) -> None:
    """Печатает поля и байты каждой команды, как тест спецификации."""
    for index, instruction in enumerate(program):
        print(f"{index:4}: {instruction.spec.mnemonic:<4} "
              f"Тест ({instruction.describe()}):")
        print(f"{'':11}{format_bytes(encode(instruction))}")


def print_machine_code(program: list[Instruction]) -> None:
    """Печатает машинный код каждой команды в байтовом формате."""
    for index, instruction in enumerate(program):
        print(f"{index:4}: {instruction.spec.mnemonic:<4} "
              f"{format_bytes(encode(instruction))}")


def main(argv: list[str] | None = None) -> int:
    """Ассемблирует программу.

    Args:
        argv: Аргументы командной строки без имени программы.

    Returns:
        Код возврата: 0 — успех, 1 — ошибка.
    """
    arguments = build_argument_parser().parse_args(argv)
    try:
        text = arguments.input.read_text(encoding="utf-8")
        program = parse_program(text)
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_bytes(encode_program(program))
    except (OSError, UnicodeDecodeError) as error:
        print(f"Ошибка работы с файлом: {error}", file=sys.stderr)
        return EXIT_FAILURE
    except AssemblerError as error:
        print(f"{arguments.input}: {error}", file=sys.stderr)
        return EXIT_FAILURE
    if arguments.test == TEST_ALL:
        print_test(program)
    elif arguments.test == TEST_FIELDS:
        print_fields(program)
    elif arguments.test == TEST_BYTES:
        print_machine_code(program)
    print(f"Ассемблировано команд: {len(program)}")
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
