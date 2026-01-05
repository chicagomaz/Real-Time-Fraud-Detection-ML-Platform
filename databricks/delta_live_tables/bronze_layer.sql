-- Bronze Layer: Raw transaction ingestion
CREATE OR REFRESH STREAMING LIVE TABLE bronze_transactions
COMMENT "Raw transaction stream from Kafka"
AS SELECT
  *,
  current_timestamp() as ingestion_timestamp,
  date(timestamp) as transaction_date
FROM cloud_files("/mnt/streaming/transactions", "json")
