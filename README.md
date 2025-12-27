# Real-Time Fraud Detection ML Platform

## 📌 Project Overview

This project implements an **end-to-end multi-cloud ML platform** for **Real-Time Fraud Detection**.
It spans two cloud providers:

- **Azure Databricks**: streaming feature engineering with Delta Live Tables (bronze/silver/gold medallion architecture)
- **GCP (BigQuery + Vertex AI)**: scalable feature store, ML training, and model serving

The system integrates **Apache Kafka** for streaming ingestion, **XGBoost + MLflow** for model training and tracking, a **Redis**-backed online feature store for low-latency serving, and a **FastAPI** inference API with Prometheus/Grafana monitoring, drift detection, and an A/B testing framework.

```
Transaction Sources → Kafka → Databricks (Delta Live Tables) → BigQuery (Feature Store)
     → Vertex AI (Training) → FastAPI + Redis (Serving) → Real-Time Predictions
                                                          → Prometheus/Grafana (Monitoring)
```

## ✨ Features

- **Streaming Feature Engineering**
    - Kafka-based transaction ingestion with configurable fraud patterns
    - Delta Live Tables with bronze (raw), silver (cleaned + quality constraints), and gold (windowed aggregations) layers
    - Sliding window aggregations (5-minute window, 1-minute slide)
    - Point-in-time correct feature joins to prevent data leakage

- **Dual-Layer Feature Store**
    - **Online store** (Redis): sub-millisecond feature lookups with TTL caching
    - **Offline store** (BigQuery): historical feature retrieval with point-in-time joins
    - Feature registry with metadata tracking and lineage
    - Feature health monitoring with staleness detection

- **ML Training Pipeline**
    - XGBoost classifier with MLflow experiment tracking
    - Grid search hyperparameter tuning with cross-validation
    - Model quality gates (min AUC 0.85, precision 0.80, recall 0.70)
    - Model registry with versioning, promotion, and comparison

- **Real-Time Inference API (FastAPI)**
    - `POST /predict` — single transaction fraud scoring with explainability
    - `POST /batch_predict` — batch predictions (up to 100 per request)
    - `GET /health` — service health with Redis/model status
    - `GET /metrics` — Prometheus metrics endpoint
    - `GET /feature_importance` — model feature importance scores
    - API key authentication and rate limiting

- **Production Monitoring**
    - Prometheus metrics collection + Grafana dashboards
    - KS-test and PSI-based feature drift detection
    - Performance monitoring with latency percentiles (P50/P95/P99)
    - Alert manager with configurable rules and cooldown periods
    - A/B testing framework for model comparison

- **Containerized with Docker & Docker Compose**
    - Redis, Kafka, Zookeeper, stream processor, feature server, model server, Prometheus, Grafana all containerized
    - Non-root container users for security
    - Terraform IaC for GCP infrastructure (BigQuery, Vertex AI)

## 📁 Project Structure

```
fraud-detection-ml-platform/
├── api/                          # FastAPI inference API
│   ├── main.py                   # Core API with predict/health/metrics endpoints
│   ├── models/                   # Pydantic request/response models
│   ├── routes/                   # Route modules (inference, features, monitoring)
│   └── utils/                    # Authentication and rate limiting
├── streaming/                    # Kafka streaming pipeline
│   ├── producers/                # Transaction, merchant, and user event generators
│   ├── processors/               # Feature calculator, anomaly detector, windowed aggregator
│   └── config/                   # Streaming configuration
├── databricks/                   # Azure Databricks components
│   ├── delta_live_tables/        # Bronze/silver/gold SQL layers
│   ├── notebooks/                # Setup, feature engineering, streaming, training notebooks
│   ├── jobs/                     # Job scheduling configuration
│   └── unity_catalog/            # Catalog setup
├── bigquery/                     # GCP BigQuery components
│   ├── schemas/                  # Feature store, training, monitoring schemas
│   ├── procedures/               # Point-in-time join, aggregation, backfill procedures
│   ├── views/                    # Feature health monitoring views
│   └── ml_models/                # BQML fraud detection model and evaluation queries
├── feature_store/                # Dual-layer feature store
│   ├── feature_definitions.py    # Feature schema and entity definitions
│   ├── online_store.py           # Redis-backed online store
│   ├── offline_store.py          # BigQuery-backed offline store
│   ├── feature_server.py         # FastAPI feature serving endpoint
│   └── registry.py               # Feature metadata and lineage registry
├── ml_platform/                  # ML training and serving platform
│   ├── training/                 # XGBoost trainer, hyperparameter tuning, model validator
│   ├── serving/                  # Model server, batch predictor, A/B testing
│   ├── monitoring/               # Drift detector, performance monitor, alerting
│   └── registry/                 # Model registry with versioning
├── infrastructure/               # Infrastructure as Code
│   ├── docker/                   # Dockerfiles (model_server, feature_server, stream_processor)
│   └── terraform/                # Terraform modules (BigQuery, Vertex AI)
├── monitoring/                   # Observability stack
│   ├── prometheus.yml            # Prometheus scrape configuration
│   ├── alerts/                   # Alert rules
│   └── grafana/                  # Dashboard configurations
├── tests/                        # Test suite
│   ├── unit/                     # Unit tests (feature engineering, API, validation)
│   ├── integration/              # Integration tests (E2E, feature store)
│   └── load/                     # Locust load tests
├── docs/                         # Documentation
├── mockups/                      # Interactive UI mockups (dashboard, API docs, architecture)
├── scripts/                      # Setup, deploy, and test runner scripts
├── docker-compose.yml            # Local development stack
├── Makefile                      # Build automation
├── requirements.txt              # Python dependencies
└── .env.example                  # Environment variable template
```

## ⚙️ Setup (Local Development)

### 1. Prerequisites

- Python 3.9+
- Docker & Docker Compose
- GCP Account with BigQuery/Vertex AI enabled
- Azure Account with Databricks workspace
- Terraform 1.5+

### 2. Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with:

```bash
# GCP
GCP_PROJECT_ID=your-gcp-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
BIGQUERY_DATASET=feature_store

# Azure/Databricks
DATABRICKS_HOST=https://your-workspace.azuredatabricks.net
DATABRICKS_TOKEN=your-databricks-token

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092

# API Security
API_KEYS={"your-api-key": {"name": "development", "rate_limit": 1000}}
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# MLflow
MLFLOW_TRACKING_URI=http://localhost:5000
```

### 3. Start the stack

```bash
make setup
source venv/bin/activate
docker compose up -d
```

Stop it:

```bash
docker compose down
```

## 🖥 Usage

### Inference API

Access at `http://localhost:8000`:

```bash
curl -X POST http://localhost:8000/predict \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "txn_123",
    "user_id": "user_456",
    "merchant_id": "merchant_789",
    "amount": 250.00,
    "merchant_category": "retail"
  }'
```

### Monitoring

- **API Docs**: http://localhost:8000/docs
- **Grafana**: http://localhost:3000
- **Prometheus**: http://localhost:9090

### Testing

```bash
# Unit tests
make test

# Integration tests (requires running services)
make test-integration

# Load tests
make test-load
```

## 📊 Performance

| Metric | Target |
|---|---|
| Throughput | 10,000+ predictions/sec |
| Latency (P99) | <100ms |
| Feature Freshness | <5 minutes |
| Model Precision | 94% at 85% recall |

## 🐛 Troubleshooting

- **Redis connection refused** → ensure Redis is running: `docker compose up redis -d`
- **Model not loaded** → check `MODEL_PATH` in `.env` points to valid `.pkl` files
- **Kafka not ready** → increase healthcheck retries in `docker-compose.yml`
- **BigQuery auth error** → verify `GOOGLE_APPLICATION_CREDENTIALS` path
- **Databricks connection** → confirm `DATABRICKS_HOST` and `DATABRICKS_TOKEN` are set

## 📖 References

- [Apache Kafka](https://kafka.apache.org/)
- [Azure Databricks](https://learn.microsoft.com/en-us/azure/databricks/)
- [Google BigQuery](https://cloud.google.com/bigquery)
- [Vertex AI](https://cloud.google.com/vertex-ai)
- [FastAPI](https://fastapi.tiangolo.com/)
- [XGBoost](https://xgboost.readthedocs.io/)
- [MLflow](https://mlflow.org/)
- [Prometheus](https://prometheus.io/)
