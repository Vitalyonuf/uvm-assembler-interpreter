#!/usr/bin/env bash
# Этап 5 с вводом данных: вектор из 10 чисел и число для сравнения
# вводятся с клавиатуры, программа на ассемблере УВМ составляется
# автоматически, ассемблируется и выполняется.
source "$(dirname "$0")/common.sh"

LENGTH=10
MAX_CONSTANT=1023
DEFAULT_NUMBER=144
SOURCE_ADDRESS=100
RESULT_ADDRESS=200
NAME="input_task"

# Читает целое число 0..1023; повторяет вопрос при ошибке.
# Пустой ввод заменяется значением по умолчанию, если оно задано.
read_number() {
    local prompt="$1" default="${2:-}" value
    while true; do
        read -r -p "$prompt" value || return 1
        value="${value:-$default}"
        if [[ "$value" =~ ^[0-9]+$ ]] && ((10#$value <= MAX_CONSTANT)); then
            echo $((10#$value))
            return
        fi
        echo "  нужно целое число от 0 до $MAX_CONSTANT" >&2
    done
}

step "Ввод данных"
echo "Введите $LENGTH чисел вектора (каждое от 0 до $MAX_CONSTANT)."
# Останавливает скрипт, если ввод закончился раньше времени.
input_ended() {
    echo >&2
    echo "Ввод прерван: данные введены не полностью" >&2
    exit 1
}

VECTOR=()
for ((i = 0; i < LENGTH; i++)); do
    value="$(read_number "  элемент $i: ")" || input_ended
    VECTOR+=("$value")
done
NUMBER="$(read_number "Число для сравнения [$DEFAULT_NUMBER]: " \
    "$DEFAULT_NUMBER")" || input_ended

# Составляет программу: заполнение вектора и поэлементное «!=».
generate_program() {
    echo "; Программа составлена по введённым данным."
    echo "; Вектор: ${VECTOR[*]}; число: $NUMBER"
    echo "ldc r0, $SOURCE_ADDRESS"
    echo "ldc r1, $RESULT_ADDRESS"
    echo "ldc r5, $NUMBER"
    for ((i = 0; i < LENGTH; i++)); do
        echo "ldc r2, ${VECTOR[i]}"
        echo "st  [r0 + $i], r2"
    done
    for ((i = 0; i < LENGTH; i++)); do
        echo "ld  r2, [$((SOURCE_ADDRESS + i))]"
        echo "neq r3, r2, r5"
        echo "st  [r1 + $i], r3"
    done
}

generate_program > "$BUILD_DIR/$NAME.asm"

step "Программа на языке ассемблера ($BUILD_DIR/$NAME.asm)"
cat "$BUILD_DIR/$NAME.asm"

step "Ассемблирование и выполнение"
run_app assemble -i "$BUILD_DIR/$NAME.asm" -o "$BUILD_DIR/$NAME.bin"
run_app execute -i "$BUILD_DIR/$NAME.bin" -d "$BUILD_DIR/$NAME.csv" \
    -r "$SOURCE_ADDRESS-$((RESULT_ADDRESS + LENGTH - 1))"

step "Результат: элемент != $NUMBER (1 — не равен, 0 — равен)"
echo "адрес,вектор | адрес,результат"
paste -d '|' <(sed -n "2,$((LENGTH + 1))p" "$BUILD_DIR/$NAME.csv") \
    <(sed -n "$((RESULT_ADDRESS - SOURCE_ADDRESS + 2)),\
$((RESULT_ADDRESS - SOURCE_ADDRESS + LENGTH + 1))p" \
        "$BUILD_DIR/$NAME.csv")
