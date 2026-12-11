"""Модель памяти УВМ: память команд, память данных и регистры.

Память команд и память данных разделены. Память команд хранит
машинный код программы и доступна только для чтения. Память данных и
регистры — массивы целых чисел, изначально заполненные нулями.
"""

from dataclasses import dataclass, field

from src.errors import MachineError
from src.isa import INSTRUCTION_SIZE

DATA_MEMORY_SIZE = 4096
REGISTER_COUNT = 64


@dataclass
class Memory:
    """Состояние памяти виртуальной машины.

    Attributes:
        code: Память команд — машинный код программы.
        data: Память данных.
        registers: Регистры r0—r63.
    """

    code: bytes
    data: list[int] = field(
        default_factory=lambda: [0] * DATA_MEMORY_SIZE)
    registers: list[int] = field(
        default_factory=lambda: [0] * REGISTER_COUNT)

    def __post_init__(self) -> None:
        """Проверяет, что программа состоит из целых команд.

        Raises:
            MachineError: Длина кода не кратна размеру команды.
        """
        if len(self.code) % INSTRUCTION_SIZE:
            raise MachineError(
                f"размер программы {len(self.code)} байт не кратен "
                f"размеру команды ({INSTRUCTION_SIZE} байт)")

    @property
    def instruction_count(self) -> int:
        """Число команд в памяти команд."""
        return len(self.code) // INSTRUCTION_SIZE

    def fetch(self, index: int) -> bytes:
        """Читает машинный код команды с заданным номером."""
        start = index * INSTRUCTION_SIZE
        return self.code[start:start + INSTRUCTION_SIZE]

    def check_address(self, address: int) -> None:
        """Проверяет адрес памяти данных.

        Raises:
            MachineError: Адрес вне памяти данных.
        """
        if not 0 <= address < len(self.data):
            raise MachineError(
                f"адрес {address} вне памяти данных "
                f"(0..{len(self.data) - 1})")

    def load(self, address: int) -> int:
        """Читает значение из памяти данных."""
        self.check_address(address)
        return self.data[address]

    def store(self, address: int, value: int) -> None:
        """Записывает значение в память данных."""
        self.check_address(address)
        self.data[address] = value
