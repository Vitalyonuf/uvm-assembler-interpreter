#!/usr/bin/env bash
# Этап 5: тестовая задача и три примера с различными данными.
source "$(dirname "$0")/common.sh"

# Ассемблирует и выполняет программу, печатает вектор и результат.
solve() {
    local name="$1"
    step "$(head -n 2 "$PROGRAMS/$name.asm" | sed 's/^; //' | tr '\n' ' ')"
    grep -E '^; (Вектор|Ожидается)' "$PROGRAMS/$name.asm"
    run_app assemble -i "$PROGRAMS/$name.asm" -o "$BUILD_DIR/$name.bin"
    run_app execute -i "$BUILD_DIR/$name.bin" \
        -d "$BUILD_DIR/$name.csv" -r 100-209
    echo "адрес,вектор | адрес,результат"
    paste -d '|' <(sed -n '2,11p' "$BUILD_DIR/$name.csv") \
        <(sed -n '102,111p' "$BUILD_DIR/$name.csv")
}

solve task_neq_144
solve example_1_sensors
solve example_2_all_equal
solve example_3_boundaries
