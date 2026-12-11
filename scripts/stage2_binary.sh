#!/usr/bin/env bash
# Этап 2: машинный код, двоичный файл и число ассемблированных команд.
# Режим тестирования «-t bytes» выводит байты каждой команды, как в тесте
# из спецификации УВМ; вывод и двоичный файл сравниваются со спецификацией.
source "$(dirname "$0")/common.sh"

step "Файл на языке ассемблера со всеми тестами спецификации УВМ"
cat "$PROGRAMS/spec_tests.asm"

step "Режим тестирования «-t»: поля и значения каждой команды и её байты"
echo "\$ ./run.sh assemble -i programs/spec_tests.asm -o build/spec_tests.bin -t"
run_app assemble -i "$PROGRAMS/spec_tests.asm" \
    -o "$BUILD_DIR/spec_tests.bin" -t

step "Режим тестирования этапа 2: результат в байтовом формате"
echo "\$ ./run.sh assemble -i programs/spec_tests.asm -o build/spec_tests.bin -t bytes"
OUTPUT=$("$APP" assemble -i "$PROGRAMS/spec_tests.asm" \
    -o "$BUILD_DIR/spec_tests.bin" -t bytes)
echo "$OUTPUT"

step "Сравнение байтов с тестовыми последовательностями спецификации УВМ"
compare_with_spec "$OUTPUT" "$PROGRAMS/spec_expected_bytes.txt"

step "Двоичный файл-результат против байтов из спецификации"
python3 - "$PROGRAMS/spec_expected_bytes.txt" "$BUILD_DIR/spec_expected.bin" <<'PY'
import sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8")
data = bytes(int(item, 16) for item in text.replace(",", " ").split())
Path(sys.argv[2]).write_bytes(data)
PY
echo "build/spec_tests.bin (результат ассемблера):"
hexdump -C "$BUILD_DIR/spec_tests.bin"
echo "build/spec_expected.bin (байты из спецификации):"
hexdump -C "$BUILD_DIR/spec_expected.bin"
if cmp "$BUILD_DIR/spec_tests.bin" "$BUILD_DIR/spec_expected.bin"; then
    echo "РЕЗУЛЬТАТ: двоичный файл ИДЕНТИЧЕН тестовым последовательностям"
fi

step "Обычный режим: только число ассемблированных команд"
run_app assemble -i "$PROGRAMS/spec_tests.asm" \
    -o "$BUILD_DIR/spec_tests.bin"
