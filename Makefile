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
	python3 -m flake8 src/
	python3 -m flake8 pac-man.py
	python3 -m flake8 package.py
	python3 -m mypy src/ --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
	python3 -m mypy pac-man.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
	python3 -m mypy package.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	python3 -m flake8 src/
	python3 -m flake8 pac-man.py
	python3 -m flake8 package.py
	python3 -m mypy src/ --strict
	python3 -m mypy pac-man.py --strict
	python3 -m mypy package.py --strict
