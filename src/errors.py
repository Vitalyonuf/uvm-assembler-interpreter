"""Иерархия исключений ассемблера и интерпретатора."""


class UvmError(Exception):
    """Базовая ошибка учебной виртуальной машины."""


class AssemblerError(UvmError):
    """Ошибка в тексте программы на языке ассемблера.

    Attributes:
        message: Описание ошибки.
        line: Номер строки исходного файла, начиная с 1.
    """

    def __init__(self, message: str, line: int) -> None:
        """Сохраняет описание ошибки и номер строки."""
        super().__init__(message)
        self.message = message
        self.line = line

    def __str__(self) -> str:
        """Формирует сообщение об ошибке для пользователя."""
        return f"строка {self.line}: {self.message}"


class MachineError(UvmError):
    """Ошибка выполнения программы на виртуальной машине."""
