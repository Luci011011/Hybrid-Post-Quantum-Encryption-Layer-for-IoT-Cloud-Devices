#!/bin/bash
# Test Runner Script

set -e

echo "Running test suite..."

# Run pytest with coverage
pytest tests/ -v --cov=crypto --cov=iot_client --cov=cloud_gateway --cov-report=html --cov-report=term

echo "Tests complete! Coverage report generated in htmlcov/"

