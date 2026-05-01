.PHONY: install test lint format build deploy clean

# Variables
PYTHON := python3
PIP := pip
ECR_URL ?= $(shell cd terraform && terraform output -raw ecr_repository_url 2>/dev/null)
IMAGE_TAG ?= latest

# Development
install:
	$(PIP) install -e ".[dev]"

test:
	pytest tests/ -v --cov=security_agent --cov-report=html

lint:
	black --check src/ tests/
	isort --check-only src/ tests/
	mypy src/

format:
	black src/ tests/
	isort src/ tests/

# Docker
build:
	docker build -t security-agent:$(IMAGE_TAG) -f docker/Dockerfile .

push: build
	docker tag security-agent:$(IMAGE_TAG) $(ECR_URL):$(IMAGE_TAG)
	docker push $(ECR_URL):$(IMAGE_TAG)

# Terraform
init:
	cd terraform && terraform init

plan:
	cd terraform && terraform plan

apply:
	cd terraform && terraform apply

destroy:
	cd terraform && terraform destroy

# Cleanup
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Help
help:
	@echo "Available targets:"
	@echo "  install  - Install dependencies"
	@echo "  test     - Run tests with coverage"
	@echo "  lint     - Check code style"
	@echo "  format   - Format code"
	@echo "  build    - Build Docker image"
	@echo "  push     - Push to ECR"
	@echo "  init     - Initialize Terraform"
	@echo "  plan     - Plan Terraform changes"
	@echo "  apply    - Apply Terraform changes"
	@echo "  clean    - Clean build artifacts"
