.PHONY: help install dev test test-unit test-api lint format type-check clean run docs

help:
	@echo "AutoCross Engine - Makefile Commands"
	@echo "===================================="
	@echo ""
	@echo "Setup & Install:"
	@echo "  make install          - Install dependencies"
	@echo "  make dev-install      - Install dev dependencies"
	@echo ""
	@echo "Running:"
	@echo "  make run              - Start development server"
	@echo "  make run-prod         - Start production server"
	@echo ""
	@echo "Testing:"
	@echo "  make test             - Run all tests"
	@echo "  make test-unit        - Run unit tests (domain only, no DB)"
	@echo "  make test-api         - Run API integration tests"
	@echo "  make coverage         - Run tests with coverage report"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint             - Run flake8 linter"
	@echo "  make format           - Format code with black & isort"
	@echo "  make type-check       - Run mypy type checking"
	@echo "  make qa               - Run all code quality checks"
	@echo ""
	@echo "Database:"
	@echo "  make db-init          - Initialize database"
	@echo "  make db-clean         - Delete SQLite database"
	@echo ""
	@echo "Utility:"
	@echo "  make clean            - Clean build artifacts"
	@echo "  make venv             - Create virtual environment"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install pytest pytest-asyncio pytest-cov mypy black flake8 isort python-dotenv

venv:
	python -m venv venv
	@echo "Virtual environment created. Activate it with:"
	@echo "  source venv/bin/activate  (Linux/macOS)"
	@echo "  venv\\Scripts\\activate    (Windows)"

run:
	python autocross_engine/main.py

run-prod:
	uvicorn autocross_engine.infrastructure.web.api:app --host 0.0.0.0 --port 8000 --workers 4

test:
	pytest

test-unit:
	pytest autocross_engine/tests/test_domain/ -v

test-api:
	pytest autocross_engine/tests/test_api/ -v

coverage:
	pytest --cov=autocross_engine --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

lint:
	flake8 autocross_engine --max-line-length=88 --ignore=E203,W503

format:
	black autocross_engine
	isort autocross_engine --profile black

type-check:
	mypy autocross_engine --ignore-missing-imports

qa: lint type-check test
	@echo "✅ All quality checks passed!"

db-init:
	python -c "import asyncio; from autocross_engine.infrastructure.database import init_db; asyncio.run(init_db())"

db-clean:
	rm -f autocross.db

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf build dist *.egg-info

.DEFAULT_GOAL := help

