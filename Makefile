.SILENT:
.ONESHELL:
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c

PYTHON ?= python3
UV := uv
INSTALL_CMD_DEV := sync --all-groups
TOML_FILE := pyproject.toml
PACKAGE_MNG := pyinstaller
VENV ?= .venv
PY = $(VENV)/bin/python
CONFIG ?= configs.json
MYPY_FLAGS = --warn-return-any --warn-unused-ignores \
	--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
ZIP_NAME := PacMan-src.zip

.PHONY: install run debug clean lint lint-strict package

install:
	@echo -e "\033[0;34mStarting project installation\033[0m"
	@if ! command -v uv > /dev/null 2>&1; then \
		echo -e "\033[0;31mERROR: 'uv' was not found. Please verify that uv is installed and accessible from global path. Exiting.\033[0m"; \
		exit 1; \
	fi
	$(UV) $(INSTALL_CMD_DEV);
	@echo -e "\033[0;32mProject successfully installed ✓\033[0m"

run: install
	$(UV) run pac-man.py "$(CONFIG)"

debug: install
	$(UV) run -m pdb pac-man.py "$(CONFIG)"

clean:
	@echo -e "\033[0;34mRemoving python caches, build and dist\033[0m"
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	find . -name .mypy_cache -type d -prune -exec rm -rf {} +
	rm -rf build dist src/*.egg-info
	@echo -e "\033[0;32mcaches, build and dist files and folders successfully removed ✓\033[0m"

lint: install
	$(UV) run -m flake8 src
	$(UV) run mypy src --explicit-package-bases $(MYPY_FLAGS)

lint-strict: install
	$(UV) run -m flake8 src
	$(UV) run -m mypy src --explicit-package-bases --strict --ignore-missing-imports $(MYPY_FLAGS)

test:
	$(UV) run -m pytest

re: clean install

package: clean install 
	$(UV) run pyinstaller --clean --noconfirm build.spec
	zip -r dist/PacMan.zip dist/PacMan
	zip -j -g dist/PacMan.zip dist/PacMan/_internal/configs/instructions.md
	zip -d dist/PacMan.zip dist/PacMan/_internal/configs/instructions.md
	cp configs/instructions.md dist


