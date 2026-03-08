.PHONY: help install test lint format clean run docker-build docker-run

# Variables
PYTHON = python
PIP = pip
REQUIREMENTS = requirements.txt

help: ## Show this help message
	@echo "AcoustoSolver Development Commands"
	@echo "----------------------------------"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install project dependencies (dev mode)
	$(PIP) install -e .[all]

test: ## Run the full test suite using Pytest
	pytest tests/ -v

lint: ## Run code linter using Ruff
	ruff check .

format: ## Format code using Ruff
	ruff check --fix .
	ruff format .

clean: ## Clean Python build artifacts and cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/

run: ## Run the Streamlit interactive app locally
	streamlit run app.py

docker-build: ## Build the Docker container for deployment
	docker build -t acoustosolver:latest .

docker-run: ## Run the Docker container
	docker run -p 8501:8501 acoustosolver:latest
