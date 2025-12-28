.PHONY: help setup install test lint format clean build deploy

# Variables
PYTHON := python3
PIP := $(PYTHON) -m pip
PROJECT_NAME := fraud-detection-ml-platform
GCP_PROJECT_ID ?= your-gcp-project
AZURE_SUBSCRIPTION ?= your-azure-subscription

help:
	@echo "Available commands:"
	@echo "  setup       - Set up development environment"
	@echo "  install     - Install dependencies"
	@echo "  test        - Run tests"
	@echo "  lint        - Run linting"
	@echo "  format      - Format code"
	@echo "  clean       - Clean build artifacts"
	@echo "  build       - Build Docker images"
	@echo "  deploy      - Deploy to cloud"
	@echo "  run-local   - Run locally with docker-compose"
	@echo "  generate-data - Generate sample data"

setup:
	$(PYTHON) -m venv venv
	. venv/bin/activate && $(PIP) install --upgrade pip
	. venv/bin/activate && $(PIP) install -r requirements.txt
	@echo "Setup complete. Activate venv with: source venv/bin/activate"

install:
	$(PIP) install -r requirements.txt

test:
	pytest tests/ -v --cov=. --cov-report=html

lint:
	flake8 . --config=.flake8
	mypy . --config-file=mypy.ini

format:
	black . --line-length=100
	isort . --profile black --line-length=100

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -delete
	rm -rf build/ dist/ htmlcov/ .pytest_cache/ .coverage

build:
	docker-compose build

run-local:
	docker-compose up -d
	@echo "Services started. Access:"
	@echo "  - API: http://localhost:8000"
	@echo "  - Feature Server: http://localhost:8001"
	@echo "  - Grafana: http://localhost:3000 (admin/admin)"
	@echo "  - Prometheus: http://localhost:9090"

stop-local:
	docker-compose down

generate-data:
	$(PYTHON) scripts/generate_sample_data.py --events 10000 --output data/sample_transactions.json

deploy-gcp:
	@echo "Deploying to GCP..."
	gcloud config set project $(GCP_PROJECT_ID)
	cd infrastructure/terraform/environments/prod && terraform init && terraform apply

deploy-azure:
	@echo "Deploying to Azure..."
	az account set --subscription $(AZURE_SUBSCRIPTION)
	cd infrastructure/terraform/environments/prod && terraform init && terraform apply

test-integration:
	docker-compose up -d
	sleep 30
	pytest tests/integration/ -v
	docker-compose down

test-load:
	locust -f tests/load/locustfile.py --host=http://localhost:8000

logs:
	docker-compose logs -f

health-check:
	@curl -s http://localhost:8000/health | jq .
	@curl -s http://localhost:8001/health | jq .
