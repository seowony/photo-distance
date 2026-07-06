.PHONY: setup test lint assets

setup:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -U pip && pip install -e ".[dev,db]"

test:
	. .venv/bin/activate && pytest -q

lint:
	. .venv/bin/activate && ruff check src tests scripts

assets:
	. .venv/bin/activate && python scripts/00_fetch_assets.py
