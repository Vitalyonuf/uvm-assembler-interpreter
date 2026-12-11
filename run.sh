#!/usr/bin/env bash
# Запуск ассемблера и интерпретатора учебной виртуальной машины.
#   ./run.sh assemble -i программа.asm -o программа.bin [-t [all|fields|bytes]]
#   ./run.sh execute  -i программа.bin -d дамп.csv -r 0-15
set -euo pipefail

cd "$(dirname "$0")"
case "${1:-}" in
    assemble) shift; exec python3 -m src.assembler "$@" ;;
    execute)  shift; exec python3 -m src.interpreter "$@" ;;
    *)
        echo "Использование: ./run.sh assemble|execute [параметры]" >&2
        echo "Справка: ./run.sh assemble -h, ./run.sh execute -h" >&2
        exit 2
        ;;
esac
