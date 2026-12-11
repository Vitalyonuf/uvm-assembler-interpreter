"""Общие средства тестов: ассемблирование и выполнение программ."""

from pathlib import Path

from src.asm_parser import parse_program
from src.encoder import encode_program
from src.machine import run
from src.memory import Memory

PROGRAMS = Path(__file__).resolve().parent.parent / "programs"


def run_source(text: str) -> Memory:
    """Ассемблирует и выполняет текст программы.

    Returns:
        Память машины после выполнения.
    """
    memory = Memory(encode_program(parse_program(text)))
    run(memory)
    return memory


def run_file(name: str) -> Memory:
    """Ассемблирует и выполняет программу из каталога programs."""
    return run_source((PROGRAMS / name).read_text(encoding="utf-8"))
