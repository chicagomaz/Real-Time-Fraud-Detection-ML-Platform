# Databricks notebook source
# MAGIC %md
# MAGIC # Setup Delta Tables for Fraud Detection
# MAGIC Initialize the Delta Lake tables and configurations

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE DATABASE IF NOT EXISTS fraud_detection;
# MAGIC USE fraud_detection;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS bronze_transactions (
# MAGIC   transaction_id STRING,
# MAGIC   user_id STRING,
# MAGIC   merchant_id STRING,
# MAGIC   amount DOUBLE,
# MAGIC   merchant_category STRING,
# MAGIC   timestamp TIMESTAMP,
# MAGIC   location STRING,
# MAGIC   user_location STRING,
# MAGIC   distance_from_home DOUBLE,
# MAGIC   days_since_last_transaction INT,
# MAGIC   is_weekend BOOLEAN,
# MAGIC   hour_of_day INT,
# MAGIC   device_id STRING,
# MAGIC   is_fraud BOOLEAN,
# MAGIC   ingestion_timestamp TIMESTAMP,
# MAGIC   transaction_date DATE
# MAGIC )
# MAGIC USING DELTA
# MAGIC PARTITIONED BY (transaction_date)
# MAGIC TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true');

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS fraud_detection_features (
# MAGIC   transaction_id STRING,
# MAGIC   user_id STRING,
# MAGIC   timestamp TIMESTAMP,
# MAGIC   amount DOUBLE,
# MAGIC   merchant_category STRING,
# MAGIC   distance_from_home DOUBLE,
# MAGIC   is_weekend BOOLEAN,
# MAGIC   hour_of_day INT,
# MAGIC   time_since_last DOUBLE,
# MAGIC   amount_change_ratio DOUBLE,
# MAGIC   transactions_last_hour INT,
# MAGIC   transactions_last_day INT,
# MAGIC   merchant_fraud_rate DOUBLE,
# MAGIC   merchant_transaction_count INT,
# MAGIC   user_avg_amount DOUBLE,
# MAGIC   user_stddev_amount DOUBLE,
# MAGIC   user_total_transactions INT,
# MAGIC   user_category_diversity INT,
# MAGIC   is_fraud BOOLEAN
# MAGIC )
# MAGIC USING DELTA
# MAGIC PARTITIONED BY (date(timestamp))
# MAGIC TBLPROPERTIES (
# MAGIC   'delta.autoOptimize.optimizeWrite' = 'true',
# MAGIC   'delta.autoOptimize.autoCompact' = 'true'
# MAGIC );

# COMMAND ----------

print("Delta tables created successfully!")
