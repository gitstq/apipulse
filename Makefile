.PHONY: help install install-dev test lint format clean build run

help:
	@echo "APIPulse - Available commands:"
	@echo "  make install      - Install package"
	@echo "  make install-dev  - Install with dev dependencies"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"
	@echo "  make clean        - Clean build artifacts"
	@echo "  make build        - Build package"
	@echo "  make run          - Run apipulse"

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

test:
	pytest tests/ -v

lint:
	flake8 apipulse.py
	mypy apipulse.py

format:
	black apipulse.py

clean:
	rm -rf build/ dist/ *.egg-info/ __pycache__/ .pytest_cache/ .mypy_cache/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

build:
	python -m build

run:
	python apipulse.py

# Development shortcuts
dev-test:
	python -m pytest tests/ -v --tb=short

dev-run:
	python apipulse.py $(ARGS)

# Single file executable
bundle:
	@echo "Creating single-file executable..."
	cp apipulse.py ap
	chmod +x ap
	@echo "Created 'ap' executable"
