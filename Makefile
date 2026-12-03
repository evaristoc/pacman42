PYTHON  := python3
UV		:= uv
VIRTENV	:= .venv
FLAKE8	:= flake8
SRC		:= pac-man.py
MYPY	:= mypy
TESTER	:= pytest
LINT_FL := --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
LINT_ST	:= --strict



.PHONY: all install lint lint-strict run debug clean

all: install lint lint-strict run

install:
	$(UV) sync --all-groups

run:
	$(UV) run $(PYTHON) $(SRC)

lint:
	$(UV) run $(FLAKE8) $(SRC) --exclude=src/llm_sdk/__init__.py
	$(UV) run $(MYPY) $(SRC) $(LINT_FL)

lint-strict:
	$(UV) run $(MYPY) $(SRC) $(LINT_FL) $(LINT_ST)

debug:
	$(UV) run $(PYTHON) -m pdb $(SRC)

test:
	$(UV) run $(PYTHON) -m $(TESTER)

clean:
	@echo "Cleaning up…"
	@find $(SRC_DIR) -type d -name '__pycache__' -exec rm -rf {} + || true
	rm -rf __pycache__ */__pycache__ 
	rm -rf *.egg-info */*.egg-info
	rm -rf $(VIRTENV)
	rm -rf .mypy_cache
	rm -rf storage