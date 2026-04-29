# Makefile for datagrid-react project

.PHONY: lint test clean install

lint:
	@./scripts/lint.sh

help:
	@./scripts/lint.sh --help

test:
	@echo "Running tests..."
	@# Add test commands here

install:
	@echo "Installing dependencies..."
	@pip install -r requirements.txt || echo "No requirements.txt found"
	@npm install || echo "No package.json found"

clean:
	@echo "Cleaning build artifacts..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@rm -rf .pytest_cache .ruff_cache node_modules || true
