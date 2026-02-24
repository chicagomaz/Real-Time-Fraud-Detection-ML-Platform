# Deployment Guide

## Prerequisites
- Docker and Docker Compose
- GCP account with BigQuery and Vertex AI
- Azure account with Databricks
- Terraform 1.5+

## Local Development
```bash
make setup
source venv/bin/activate
make run-local
```

## Cloud Deployment
```bash
export GCP_PROJECT_ID=your-project
make deploy-gcp
```
