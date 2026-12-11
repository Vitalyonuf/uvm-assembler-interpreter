#!/usr/bin/env bash
# Этап 1: промежуточное представление программы с тестами спецификации.
# Режим тестирования «-t fields» выводит поля и значения каждой команды,
# как в тесте из спецификации УВМ; вывод сравнивается со спецификацией.
source "$(dirname "$0")/common.sh"

step "Программа для тестов из спецификации УВМ (programs/spec_tests.asm)"
cat "$PROGRAMS/spec_tests.asm"

step "Режим тестирования «-t»: поля и значения каждой команды и её байты"
echo "\$ ./run.sh assemble -i programs/spec_tests.asm -o build/spec_tests.bin -t"
run_app assemble -i "$PROGRAMS/spec_tests.asm" \
    -o "$BUILD_DIR/spec_tests.bin" -t

step "Режим тестирования этапа 1: внутреннее представление (поля и значения)"
echo "\$ ./run.sh assemble -i programs/spec_tests.asm -o build/spec_tests.bin -t fields"
OUTPUT=$("$APP" assemble -i "$PROGRAMS/spec_tests.asm" \
    -o "$BUILD_DIR/spec_tests.bin" -t fields)
echo "$OUTPUT"

step "Сравнение полей и значений с тестами спецификации УВМ"
compare_with_spec "$OUTPUT" "$PROGRAMS/spec_expected_fields.txt"

step "Ошибки в тексте программы"
printf 'ldc r1, 5\nmov r1, r2\n' > "$BUILD_DIR/bad_command.asm"
run_app assemble -i "$BUILD_DIR/bad_command.asm" -o "$BUILD_DIR/x.bin"
printf 'ldc r1, 1024\n' > "$BUILD_DIR/bad_range.asm"
run_app assemble -i "$BUILD_DIR/bad_range.asm" -o "$BUILD_DIR/x.bin"
printf 'st r1, [r2]\n' > "$BUILD_DIR/bad_syntax.asm"
run_app assemble -i "$BUILD_DIR/bad_syntax.asm" -o "$BUILD_DIR/x.bin"
