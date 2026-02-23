#!/bin/bash
set -e

ENVIRONMENT=${1:-dev}
echo "Deploying to $ENVIRONMENT..."

# Build Docker images
docker-compose build

# Run tests
pytest tests/unit/ -v

if [ "$ENVIRONMENT" = "prod" ]; then
    echo "Running integration tests..."
    docker-compose up -d
    sleep 30
    pytest tests/integration/ -v
    docker-compose down
fi

# Deploy infrastructure
cd infrastructure/terraform/environments/$ENVIRONMENT
terraform init
terraform plan -out=tfplan
terraform apply tfplan

echo "Deployment to $ENVIRONMENT complete!"
