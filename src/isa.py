"""Система команд УВМ: форматы команд и промежуточное представление.

Каждая команда занимает 6 байт. Поля команды упакованы в целое число,
начиная с младшего бита; байты записываются от младшего к старшему
(little-endian). Поле ``A`` (биты 0—7) всегда содержит код операции.
"""

from dataclasses import dataclass

INSTRUCTION_SIZE = 6
OPCODE_FIELD = "A"


@dataclass(frozen=True)
class Field:
    """Поле команды.

    Attributes:
        name: Обозначение поля из спецификации (A, B, C, D).
        low: Номер младшего бита поля.
        width: Ширина поля в битах.
    """

    name: str
    low: int
    width: int

    @property
    def max_value(self) -> int:
        """Наибольшее значение, помещающееся в поле."""
        return (1 << self.width) - 1


@dataclass(frozen=True)
class CommandSpec:
    """Формат команды УВМ.

    Attributes:
        mnemonic: Мнемоника на языке ассемблера.
        opcode: Код операции (значение поля A).
        fields: Поля-операнды в порядке следования битов.
        title: Название команды из спецификации.
        syntax: Образец записи команды на языке ассемблера.
    """

    mnemonic: str
    opcode: int
    fields: tuple[Field, ...]
    title: str
    syntax: str


OPCODE = Field(OPCODE_FIELD, 0, 8)

COMMANDS: dict[str, CommandSpec] = {
    spec.mnemonic: spec for spec in (
        CommandSpec("ldc", 169, (Field("B", 8, 6), Field("C", 14, 10)),
                    "Загрузка константы", "ldc rB, C"),
        CommandSpec("ld", 206, (Field("B", 8, 6), Field("C", 14, 30)),
                    "Чтение значения из памяти", "ld rB, [C]"),
        CommandSpec("st", 73, (Field("B", 8, 6), Field("C", 14, 7),
                               Field("D", 21, 6)),
                    "Запись значения в память", "st [rD + C], rB"),
        CommandSpec("neq", 194, (Field("B", 8, 6), Field("C", 14, 6),
                                 Field("D", 20, 6)),
                    "Бинарная операция «!=»", "neq rC, rD, rB"),
    )
}

BY_OPCODE: dict[int, CommandSpec] = {
    spec.opcode: spec for spec in COMMANDS.values()
}


@dataclass(frozen=True)
class Instruction:
    """Команда в промежуточном представлении.

    Attributes:
        spec: Формат команды.
        operands: Значения полей-операндов по их обозначениям.
        line: Строка исходного файла либо ``None``.
    """

    spec: CommandSpec
    operands: dict[str, int]
    line: int | None = None

    def fields(self) -> list[tuple[str, int]]:
        """Возвращает все поля команды, начиная с кода операции."""
        values = [(OPCODE_FIELD, self.spec.opcode)]
        values.extend((field.name, self.operands[field.name])
                      for field in self.spec.fields)
        return values

    def describe(self) -> str:
        """Записывает поля как в тесте спецификации: A=169, B=37."""
        return ", ".join(f"{name}={value}"
                         for name, value in self.fields())
