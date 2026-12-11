"""Цикл интерпретации и выполнение команд УВМ."""

from collections.abc import Callable

from src.decoder import decode
from src.errors import MachineError
from src.isa import Instruction
from src.memory import Memory


def execute_ldc(memory: Memory, operands: dict[str, int]) -> None:
    """Загрузка константы: rB ← C."""
    memory.registers[operands["B"]] = operands["C"]


def execute_ld(memory: Memory, operands: dict[str, int]) -> None:
    """Чтение из памяти: rB ← mem[C]."""
    memory.registers[operands["B"]] = memory.load(operands["C"])


def execute_st(memory: Memory, operands: dict[str, int]) -> None:
    """Запись в память: mem[rD + C] ← rB."""
    address = memory.registers[operands["D"]] + operands["C"]
    memory.store(address, memory.registers[operands["B"]])


def execute_neq(memory: Memory, operands: dict[str, int]) -> None:
    """Операция «!=»: rC ← 1, если rD != rB, иначе 0."""
    registers = memory.registers
    registers[operands["C"]] = int(registers[operands["D"]]
                                   != registers[operands["B"]])


HANDLERS: dict[str, Callable[[Memory, dict[str, int]], None]] = {
    "ldc": execute_ldc,
    "ld": execute_ld,
    "st": execute_st,
    "neq": execute_neq,
}


def execute(memory: Memory, instruction: Instruction) -> None:
    """Выполняет одну команду.

    Raises:
        MachineError: Команда не поддерживается интерпретатором.
    """
    handler = HANDLERS.get(instruction.spec.mnemonic)
    if handler is None:
        raise MachineError(
            f"команда {instruction.spec.mnemonic} не поддерживается")
    handler(memory, instruction.operands)


def run(memory: Memory) -> int:
    """Основной цикл: чтение, декодирование и выполнение команд.

    Args:
        memory: Память с загруженной программой.

    Returns:
        Число выполненных команд.

    Raises:
        MachineError: Ошибка выполнения с номером команды.
    """
    for index in range(memory.instruction_count):
        try:
            execute(memory, decode(memory.fetch(index)))
        except MachineError as error:
            raise MachineError(f"команда {index}: {error}") from None
    return memory.instruction_count
