#!/usr/bin/env bash
# Этап 3: интерпретатор, модель памяти и копирование массива.
source "$(dirname "$0")/common.sh"

step "Ассемблирование программы копирования массива"
run_app assemble -i "$PROGRAMS/copy_array.asm" \
    -o "$BUILD_DIR/copy_array.bin"

step "Выполнение: дамп исходного массива и копии (адреса 100-209)"
run_app execute -i "$BUILD_DIR/copy_array.bin" \
    -d "$BUILD_DIR/copy_array.csv" -r 100-209

step "Исходный массив (адреса 100-109)"
sed -n '1p;2,11p' "$BUILD_DIR/copy_array.csv"

step "Копия (адреса 200-209)"
sed -n '1p;102,111p' "$BUILD_DIR/copy_array.csv"

step "Ошибки: неверный диапазон и выход за пределы памяти"
run_app execute -i "$BUILD_DIR/copy_array.bin" \
    -d "$BUILD_DIR/x.csv" -r 10-5
run_app execute -i "$BUILD_DIR/copy_array.bin" \
    -d "$BUILD_DIR/x.csv" -r 0-5000
printf 'ldc r1, 1000\nst [r1 + 127], r1\nld r2, [5000]\n' \
    > "$BUILD_DIR/bad_address.asm"
"$APP" assemble -i "$BUILD_DIR/bad_address.asm" \
    -o "$BUILD_DIR/bad_address.bin" >/dev/null
run_app execute -i "$BUILD_DIR/bad_address.bin" \
    -d "$BUILD_DIR/x.csv" -r 0-1
