"""Разбор текста на языке ассемблера УВМ.

Одна строка содержит не больше одной команды. Комментарий начинается
с символа ``;`` и длится до конца строки. Регистры записываются как
``r0``—``r63``, числа — в десятичной или шестнадцатеричной (``0x``)
системе. Мнемоники и имена регистров нечувствительны к регистру букв.
"""

import re

from src.errors import AssemblerError
from src.isa import COMMANDS, Field, Instruction

COMMENT = ";"
REGISTER = r"r(?P<{name}>\d+)"
NUMBER = r"(?P<{name}>0x[0-9a-f]+|\d+)"
SPACE = r"\s*"

OPERAND_PATTERNS = {
    "ldc": REGISTER.format(name="B") + SPACE + "," + SPACE
    + NUMBER.format(name="C"),
    "ld": REGISTER.format(name="B") + SPACE + "," + SPACE + r"\["
    + SPACE + NUMBER.format(name="C") + SPACE + r"\]",
    "st": r"\[" + SPACE + REGISTER.format(name="D") + SPACE
    + r"(?:\+" + SPACE + NUMBER.format(name="C") + SPACE + r")?\]"
    + SPACE + "," + SPACE + REGISTER.format(name="B"),
    "neq": REGISTER.format(name="C") + SPACE + "," + SPACE
    + REGISTER.format(name="D") + SPACE + "," + SPACE
    + REGISTER.format(name="B"),
}

PATTERNS = {
    mnemonic: re.compile(pattern, re.IGNORECASE)
    for mnemonic, pattern in OPERAND_PATTERNS.items()
}

DEFAULT_OPERANDS = {"C": "0"}


def check_range(field: Field, value: int, line: int) -> None:
    """Проверяет, что значение помещается в поле команды.

    Raises:
        AssemblerError: Значение не помещается в поле.
    """
    if value > field.max_value:
        raise AssemblerError(
            f"значение {value} поля {field.name} не помещается в "
            f"{field.width} бит (допустимо 0..{field.max_value})", line)


def parse_operands(mnemonic: str, text: str,
                   line: int) -> dict[str, int]:
    """Разбирает операнды команды и проверяет их диапазоны.

    Args:
        mnemonic: Мнемоника команды.
        text: Текст операндов после мнемоники.
        line: Номер строки исходного файла.

    Returns:
        Значения полей-операндов по их обозначениям.

    Raises:
        AssemblerError: Операнды записаны неверно или не помещаются.
    """
    spec = COMMANDS[mnemonic]
    match = PATTERNS[mnemonic].fullmatch(text.strip())
    if match is None:
        raise AssemblerError(
            f"неверные операнды команды {mnemonic}: ожидается "
            f"'{spec.syntax}'", line)
    operands: dict[str, int] = {}
    for field in spec.fields:
        raw = match.group(field.name) or DEFAULT_OPERANDS[field.name]
        operands[field.name] = int(raw, 0)
        check_range(field, operands[field.name], line)
    return operands


def parse_line(text: str, line: int) -> Instruction | None:
    """Разбирает одну строку программы.

    Args:
        text: Строка исходного файла.
        line: Её номер, начиная с 1.

    Returns:
        Команда либо ``None`` для пустой строки и комментария.

    Raises:
        AssemblerError: Неизвестная мнемоника или неверные операнды.
    """
    code = text.split(COMMENT, 1)[0].strip()
    if not code:
        return None
    mnemonic, *rest = code.split(maxsplit=1)
    mnemonic = mnemonic.lower()
    if mnemonic not in COMMANDS:
        known = ", ".join(COMMANDS)
        raise AssemblerError(
            f"неизвестная команда '{mnemonic}' (известны: {known})", line)
    operands = parse_operands(mnemonic, "".join(rest), line)
    return Instruction(COMMANDS[mnemonic], operands, line)


def parse_program(text: str) -> list[Instruction]:
    """Переводит текст программы в промежуточное представление.

    Args:
        text: Исходный текст на языке ассемблера.

    Returns:
        Список команд в порядке следования.
    """
    program: list[Instruction] = []
    for number, line in enumerate(text.splitlines(), start=1):
        instruction = parse_line(line, number)
        if instruction is not None:
            program.append(instruction)
    return program
