"""Перевод команд из промежуточного представления в машинный код."""

from src.isa import INSTRUCTION_SIZE, OPCODE, Instruction

BYTE_ORDER = "little"


def encode(instruction: Instruction) -> bytes:
    """Упаковывает поля команды в 6 байт.

    Args:
        instruction: Команда в промежуточном представлении.

    Returns:
        Машинный код команды, младший байт первым.
    """
    word = instruction.spec.opcode << OPCODE.low
    for field in instruction.spec.fields:
        word |= instruction.operands[field.name] << field.low
    return word.to_bytes(INSTRUCTION_SIZE, BYTE_ORDER)


def encode_program(program: list[Instruction]) -> bytes:
    """Переводит всю программу в машинный код."""
    return b"".join(encode(instruction) for instruction in program)


def format_bytes(code: bytes) -> str:
    """Записывает байты как в тесте спецификации: 0xA9, 0x65, ..."""
    return ", ".join(f"0x{byte:02X}" for byte in code)
