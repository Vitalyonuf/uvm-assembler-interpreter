"""Ассемблер УВМ: интерфейс командной строки.

Этап 1: текст программы переводится в промежуточное представление
(список объектов Instruction). В режиме тестирования (ключ ``-t``)
на экран выводится внутреннее представление программы в формате полей
и значений, как в тесте из спецификации УВМ: ``A=169, B=37, C=9``.
"""

import argparse
import sys
from pathlib import Path

from src.asm_parser import parse_program
from src.errors import AssemblerError
from src.isa import Instruction

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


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
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования: вывести поля и "
                             "значения каждой команды")
    return parser


def print_fields(program: list[Instruction]) -> None:
    """Печатает поля и значения каждой команды, как в спецификации."""
    for index, instruction in enumerate(program):
        print(f"{index:4}: {instruction.spec.mnemonic:<4} "
              f"{instruction.describe()}")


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
    except (OSError, UnicodeDecodeError) as error:
        print(f"Ошибка чтения файла: {error}", file=sys.stderr)
        return EXIT_FAILURE
    except AssemblerError as error:
        print(f"{arguments.input}: {error}", file=sys.stderr)
        return EXIT_FAILURE
    if arguments.test:
        print_fields(program)
    print(f"Разобрано команд: {len(program)}")
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
