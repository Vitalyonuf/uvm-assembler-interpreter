PYTHON ?= python3
ARGS ?=

.PHONY: help assemble execute test lint clean

help:
	@echo "make assemble ARGS='...'  - запустить ассемблер"
	@echo "make execute  ARGS='...'  - запустить интерпретатор"
	@echo "make test                 - запустить тесты"
	@echo "make lint                 - проверить оформление кода"
	@echo "make clean                - удалить временные файлы"

assemble:
	$(PYTHON) -m src.assembler $(ARGS)

execute:
	$(PYTHON) -m src.interpreter $(ARGS)

test:
	$(PYTHON) -m unittest discover -s tests -t . -v

lint:
	$(PYTHON) tools/check_style.py

clean:
	rm -rf build
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
