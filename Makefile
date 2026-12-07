.SILENT:
.ONESHELL:
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c

PYTHON ?= python3
INSTALL := uv
INSTALL_CMD_DEV := sync --all-groups
TOML_FILE := pyproject.toml
PACKAGE_MNG := pyinstaller
VENV ?= .venv
PY = $(VENV)/bin/python
CONFIG ?= configs.json
MYPY_FLAGS = --warn-return-any --warn-unused-ignores \
	--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

.PHONY: install run debug clean lint lint-strict package

install:
	@echo -e -e "\033[0;34mStarting project installation\033[0m"
	@if ! command -v uv > /dev/null 2>&1; then \
		echo -e "\033[0;31mERROR: 'uv' was not found. Please verify that uv is installed and accessible from global path. Exiting.\033[0m"; \
		exit 1; \
	fi
	$(INSTALL) $(INSTALL_CMD_DEV);
	@echo -e "\033[0;32mProject successfully installed ✓\033[0m"

run:
	$(PY) pac-man.py "$(CONFIG)"

debug:
	$(PY) -m pdb pac-man.py "$(CONFIG)"

clean:
	@echo -e "\033[0;34mRemoving python caches, build and dist\033[0m"
	@rm -rf __pycache__ pacman/__pycache__ .mypy_cache .pytest_cache .venv build dist
	@echo -e "\033[0;32mcaches, build and dist files and folders successfully removed ✓\033[0m"

lint:
	$(PY) -m flake8 src
	$(PY) -m mypy $(MYPY_FLAGS) src

lint-strict:
	$(PY) -m flake8 src
	$(PY) -m mypy src --strict --ignore-missing-imports

test:
	$(INSTALL) run pytest

re: clean install

package: re
	@echo -e "\033[0;34mCreating package\033[0m"
	$(INSTALL) run $(PACKAGE_MNG) --onefile pac-man.py
	@cp -r ./tests ./dist
	@cp -r ./configs ./dist
	@cp $(TOML_FILE) ./dist
	@echo -e "\033[0;32mpackage successfully created ✓\033[0m"
