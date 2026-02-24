# Troubleshooting Guide

## Common Issues

### API returns 503
- Check if model is loaded: `curl localhost:8000/health`
- Verify model files exist in `./models/`

### High latency
- Check Redis connection: `redis-cli ping`
- Monitor with: `curl localhost:8000/metrics`

### Feature staleness
- Check Kafka consumer lag
- Verify streaming pipeline is running in Databricks

### Model drift detected
- Review drift metrics in Grafana dashboard
- Consider retraining with recent data
