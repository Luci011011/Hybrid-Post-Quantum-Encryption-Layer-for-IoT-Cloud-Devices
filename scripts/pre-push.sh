#!/bin/bash
# Pre-push validation script

set -e

echo "🔍 Running pre-push checks..."

# Check for placeholder usernames
echo "Checking for placeholder usernames..."
if grep -r "YOUR_USERNAME" . --exclude-dir=.git --exclude-dir=venv --exclude-dir=__pycache__ 2>/dev/null; then
    echo "⚠️  Warning: Found placeholder 'YOUR_USERNAME' in files"
    echo "   Please replace with your actual GitHub username"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check for sensitive data
echo "Checking for sensitive data..."
if find . -name "*.key" -o -name "*.pem" -o -name "*.secret" | grep -v ".git" | grep -v "certificates/private"; then
    echo "⚠️  Warning: Found potential sensitive files"
    echo "   Make sure these are in .gitignore"
fi

# Run tests
echo "Running tests..."
if command -v pytest &> /dev/null; then
    pytest tests/ -v || {
        echo "❌ Tests failed!"
        exit 1
    }
else
    echo "⚠️  pytest not found, skipping tests"
fi

# Check code style
echo "Checking code style..."
if command -v black &> /dev/null; then
    black --check crypto/ iot_client/ cloud_gateway/ tests/ || {
        echo "⚠️  Code style issues found (run 'black' to fix)"
    }
else
    echo "⚠️  black not found, skipping style check"
fi

# Check for large files
echo "Checking for large files..."
if find . -type f -size +10M ! -path "./.git/*" ! -path "./venv/*" ! -path "./__pycache__/*"; then
    echo "⚠️  Warning: Found large files (>10MB)"
    echo "   Consider using Git LFS or excluding them"
fi

echo "✅ Pre-push checks complete!"

