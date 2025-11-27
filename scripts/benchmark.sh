#!/bin/bash
# Benchmark Runner Script

set -e

echo "Running performance benchmarks..."

# Create results directory
mkdir -p benchmarks/results

# Run benchmarks
python benchmarks/run_benchmarks.py

echo "Benchmarks complete! Results saved in benchmarks/results/"

