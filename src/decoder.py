"""Перевод машинного кода команды в промежуточное представление."""

from src.encoder import BYTE_ORDER
from src.errors import MachineError
from src.isa import BY_OPCODE, INSTRUCTION_SIZE, OPCODE, Instruction


def extract(word: int, low: int, width: int) -> int:
    """Извлекает из числа поле заданной ширины."""
    return (word >> low) & ((1 << width) - 1)


def decode(code: bytes) -> Instruction:
    """Распаковывает 6 байт машинного кода в команду.

    Args:
        code: Машинный код одной команды.

    Returns:
        Команда в промежуточном представлении.

    Raises:
        MachineError: Неверная длина или неизвестный код операции.
    """
    if len(code) != INSTRUCTION_SIZE:
        raise MachineError(
            f"команда должна занимать {INSTRUCTION_SIZE} байт, "
            f"получено {len(code)}")
    word = int.from_bytes(code, BYTE_ORDER)
    opcode = extract(word, OPCODE.low, OPCODE.width)
    if opcode not in BY_OPCODE:
        raise MachineError(f"неизвестный код операции {opcode}")
    spec = BY_OPCODE[opcode]
    operands = {field.name: extract(word, field.low, field.width)
                for field in spec.fields}
    return Instruction(spec, operands)
