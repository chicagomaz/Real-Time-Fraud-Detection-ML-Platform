#!/bin/bash
set -e

echo "Running test suite..."

# Unit tests
echo "=== Unit Tests ==="
pytest tests/unit/ -v --cov=. --cov-report=term-missing

# Integration tests (if services are running)
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "=== Integration Tests ==="
    pytest tests/integration/ -v
else
    echo "Skipping integration tests (services not running)"
fi

echo "All tests complete!"
