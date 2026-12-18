PYTHON ?= python3
MAIN ?= pac-man.py
CONFIG ?= config.json

.PHONY: install run debug package clean lint lint-strict

install:
	uv sync

run:
	uv run $(PYTHON) "$(MAIN)" "$(CONFIG)"

debug:
	$(PYTHON) -m pdb "$(MAIN)" "$(CONFIG)"

package:
	uv run python package.py

clean:
	find . -type d \( -name '__pycache__' -o -name '.mypy_cache' -o -name '.pytest_cache' \) -prune -exec rm -rf {} +
	find . -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

lint:
	flake8 src/
	flake8 pac-man.py
	flake8 package.py
	mypy src/ --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
	mypy pac-man.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
	mypy package.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 src/
	flake8 pac-man.py
	mypy src/ --strict
	mypy pac-man.py --strict
