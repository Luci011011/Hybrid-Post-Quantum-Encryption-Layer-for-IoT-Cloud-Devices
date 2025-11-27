.PHONY: install test benchmark clean docker-build docker-up docker-down help

help:
	@echo "Available targets:"
	@echo "  install       - Install dependencies"
	@echo "  test          - Run tests"
	@echo "  benchmark     - Run benchmarks"
	@echo "  clean         - Clean build artifacts"
	@echo "  docker-build  - Build Docker images"
	@echo "  docker-up     - Start Docker containers"
	@echo "  docker-down   - Stop Docker containers"
	@echo "  setup-certs   - Setup certificates"

install:
	pip install -r requirements.txt

test:
	pytest tests/ -v

benchmark:
	python benchmarks/run_benchmarks.py

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info

docker-build:
	docker build -f docker/Dockerfile.gateway -t pq-gateway:latest .
	docker build -f docker/Dockerfile.client -t pq-client:latest .

docker-up:
	cd docker && docker-compose up -d

docker-down:
	cd docker && docker-compose down

setup-certs:
	chmod +x scripts/setup_certificates.sh
	./scripts/setup_certificates.sh

lint:
	flake8 crypto/ iot_client/ cloud_gateway/ tests/
	pylint crypto/ iot_client/ cloud_gateway/

format:
	black crypto/ iot_client/ cloud_gateway/ tests/
	isort crypto/ iot_client/ cloud_gateway/ tests/

