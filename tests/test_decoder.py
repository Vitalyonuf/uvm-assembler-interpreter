"""Тесты перевода машинного кода в промежуточное представление."""

import unittest

from src.asm_parser import parse_line
from src.decoder import decode
from src.encoder import encode
from src.errors import MachineError
from tests.spec_data import SPEC_TESTS


class DecoderTest(unittest.TestCase):
    """Декодирование команд."""

    def test_spec_bytes(self) -> None:
        """Байты спецификации декодируются в поля спецификации."""
        for text, fields, code in SPEC_TESTS:
            with self.subTest(text=text):
                self.assertEqual(dict(decode(code).fields()), fields)

    def test_round_trip(self) -> None:
        """Кодирование и декодирование взаимно обратны."""
        for text in ("ldc r63, 1023", "ld r0, [1073741823]",
                     "st [r63 + 127], r63", "neq r0, r63, r1"):
            with self.subTest(text=text):
                instruction = parse_line(text, 1)
                decoded = decode(encode(instruction))
                self.assertEqual(decoded.fields(), instruction.fields())

    def test_unknown_opcode(self) -> None:
        """Неизвестный код операции — ошибка."""
        with self.assertRaises(MachineError):
            decode(bytes([0x01, 0, 0, 0, 0, 0]))

    def test_wrong_length(self) -> None:
        """Команда должна занимать 6 байт."""
        with self.assertRaises(MachineError):
            decode(bytes([0xA9, 0x65]))


if __name__ == "__main__":
    unittest.main()
