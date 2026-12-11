"""Дамп памяти данных в формате CSV."""

import csv
import re
from pathlib import Path

from src.errors import MachineError

RANGE_PATTERN = re.compile(r"(\d+)\s*[-:]\s*(\d+)")
HEADER = ("address", "value")


def parse_range(text: str, size: int) -> range:
    """Разбирает диапазон адресов вида ``100-109`` (включительно).

    Args:
        text: Запись диапазона: начало и конец через ``-`` или ``:``.
        size: Размер памяти данных.

    Returns:
        Диапазон адресов.

    Raises:
        MachineError: Неверная запись или выход за пределы памяти.
    """
    match = RANGE_PATTERN.fullmatch(text.strip())
    if match is None:
        raise MachineError(
            f"неверный диапазон '{text}': ожидается НАЧАЛО-КОНЕЦ")
    start, end = int(match.group(1)), int(match.group(2))
    if start > end:
        raise MachineError(f"начало диапазона {start} больше конца {end}")
    if end >= size:
        raise MachineError(
            f"конец диапазона {end} вне памяти данных (0..{size - 1})")
    return range(start, end + 1)


def write_dump(path: Path, data: list[int], addresses: range) -> None:
    """Сохраняет значения памяти данных из диапазона в файл CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows((address, data[address]) for address in addresses)
