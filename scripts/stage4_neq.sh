#!/usr/bin/env bash
# Этап 4: операция «!=» с сохранением результатов в память.
source "$(dirname "$0")/common.sh"

step "Тестовая программа для команды neq"
grep -E '^; (пара|Этап)' "$PROGRAMS/neq_test.asm"

step "Ассемблирование и выполнение"
run_app assemble -i "$PROGRAMS/neq_test.asm" -o "$BUILD_DIR/neq_test.bin"
run_app execute -i "$BUILD_DIR/neq_test.bin" \
    -d "$BUILD_DIR/neq_test.csv" -r 400-507

step "Операнды (адреса 400-415): x, y подряд"
sed -n '2,17p' "$BUILD_DIR/neq_test.csv" | paste -d ' ' - -

step "Результаты x != y (адреса 500-507)"
sed -n '102,109p' "$BUILD_DIR/neq_test.csv"
