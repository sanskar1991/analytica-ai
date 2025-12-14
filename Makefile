.PHONY: help venv install lint format test run clean ollama-pull

help:
	@echo "Targets:"
	@echo "  venv         Create virtual environment"
	@echo "  install      Install dependencies"
	@echo "  format       Format code (ruff)"
	@echo "  lint         Lint code (ruff)"
	@echo "  test         Run tests"
	@echo "  run          Run API (uvicorn) - requires app/main.py later"
	@echo "  clean        Remove caches"
	@echo "  ollama-pull  Pull default ollama model"

venv:
	python -m venv .venv

install:
	python -m pip install --upgrade pip
	pip install -r requirements.txt

format:
	ruff format .

lint:
	ruff check .

test:
	pytest -q

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache

ollama-pull:
	@echo "Pulling model: llama3.1:8b"
	ollama pull llama3.1:8b
