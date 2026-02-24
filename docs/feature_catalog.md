# Feature Catalog

## User Features
| Feature | Type | Description | SLA |
|---------|------|-------------|-----|
| user_avg_amount | FLOAT | Average transaction amount (30d) | 5min |
| user_stddev_amount | FLOAT | Transaction amount std dev | 5min |
| user_total_transactions | INT | Total transactions (30d) | 5min |
| user_category_diversity | INT | Unique merchant categories | 5min |

## Merchant Features
| Feature | Type | Description | SLA |
|---------|------|-------------|-----|
| merchant_fraud_rate | FLOAT | Historical fraud rate | 5min |
| merchant_transaction_count | INT | Transaction volume | 5min |

## Real-time Features
| Feature | Type | Description | SLA |
|---------|------|-------------|-----|
| transactions_last_hour | INT | User txns in last hour | 5sec |
| transactions_last_day | INT | User txns in last 24h | 5sec |
| time_since_last | FLOAT | Seconds since last txn | 5sec |
| amount_change_ratio | FLOAT | Amount change vs previous | 5sec |
