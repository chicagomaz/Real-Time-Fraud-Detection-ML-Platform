#!/bin/bash
set -e

echo "Setting up Fraud Detection ML Platform..."

# Check prerequisites
command -v python3 >/dev/null 2>&1 || { echo "Python 3 required"; exit 1; }
command -v docker >/dev/null 2>&1 || { echo "Docker required"; exit 1; }

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create data directories
mkdir -p data models logs

# Copy environment template
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env from template. Please update with your credentials."
fi

echo "Setup complete! Activate venv with: source venv/bin/activate"
