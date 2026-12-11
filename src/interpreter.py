"""Интерпретатор УВМ: интерфейс командной строки.

Программа загружается из двоичного файла в память команд и
выполняется. После выполнения значения памяти данных из заданного
диапазона адресов сохраняются в файл CSV.
"""

import argparse
import sys
from pathlib import Path

from src.dump import parse_range, write_dump
from src.errors import MachineError
from src.machine import run
from src.memory import Memory

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def build_argument_parser() -> argparse.ArgumentParser:
    """Создаёт описание параметров командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        prog="run.sh execute",
        description="Интерпретатор учебной виртуальной машины.")
    parser.add_argument("-i", "--input", required=True, type=Path,
                        metavar="ФАЙЛ.bin",
                        help="двоичный файл с ассемблированной программой")
    parser.add_argument("-d", "--dump", required=True, type=Path,
                        metavar="ФАЙЛ.csv",
                        help="файл для дампа памяти после выполнения")
    parser.add_argument("-r", "--range", required=True,
                        metavar="НАЧАЛО-КОНЕЦ",
                        help="диапазон адресов дампа, например 100-109")
    return parser


def execute_file(arguments: argparse.Namespace) -> str:
    """Выполняет программу и сохраняет дамп памяти.

    Returns:
        Итоговое сообщение для пользователя.
    """
    memory = Memory(arguments.input.read_bytes())
    addresses = parse_range(arguments.range, len(memory.data))
    count = run(memory)
    write_dump(arguments.dump, memory.data, addresses)
    return (f"Выполнено команд: {count}\n"
            f"Дамп памяти {addresses.start}-{addresses.stop - 1} "
            f"сохранён в {arguments.dump}")


def main(argv: list[str] | None = None) -> int:
    """Запускает интерпретатор.

    Args:
        argv: Аргументы командной строки без имени программы.

    Returns:
        Код возврата: 0 — успех, 1 — ошибка.
    """
    arguments = build_argument_parser().parse_args(argv)
    try:
        print(execute_file(arguments))
    except OSError as error:
        print(f"Ошибка работы с файлом: {error}", file=sys.stderr)
        return EXIT_FAILURE
    except MachineError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
