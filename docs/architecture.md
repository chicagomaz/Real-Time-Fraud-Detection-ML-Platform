# Architecture Guide

## System Overview

The Fraud Detection ML Platform is a multi-cloud system that processes streaming transaction data, engineers features in real-time, and serves ML predictions with sub-100ms latency.

## Data Flow

1. **Data Ingestion**: Transaction events are generated and streamed via Kafka
2. **Bronze Layer**: Raw data lands in Delta Lake tables (Databricks)
3. **Silver Layer**: Data is cleaned, validated, and enriched
4. **Gold Layer**: Aggregated features are computed in windowed operations
5. **Feature Store**: Features are stored in BigQuery (offline) and Redis (online)
6. **Model Training**: XGBoost models trained on historical features
7. **Inference**: FastAPI serves real-time predictions

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Streaming | Kafka + Databricks | Real-time data processing |
| Feature Store (Offline) | BigQuery | Historical feature storage |
| Feature Store (Online) | Redis | Low-latency feature serving |
| ML Training | XGBoost + MLflow | Model training and tracking |
| API | FastAPI | Real-time inference |
| Monitoring | Prometheus + Grafana | System observability |
| Infrastructure | Terraform | Infrastructure as Code |
| Containers | Docker + Kubernetes | Deployment |
