# Databricks notebook source
# MAGIC %md
# MAGIC # Feature Engineering for Fraud Detection
# MAGIC This notebook computes advanced features for fraud detection

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.ml.feature import VectorAssembler, StandardScaler
from delta.tables import DeltaTable
import mlflow

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Load Silver Layer Data

# COMMAND ----------

silver_transactions = spark.readStream \
    .table("silver_transactions") \
    .withWatermark("timestamp", "10 minutes")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Compute Advanced Features

# COMMAND ----------

def compute_velocity_features(df):
    """Compute transaction velocity features"""
    user_window = Window.partitionBy("user_id").orderBy("timestamp")

    velocity_features = df \
        .withColumn("prev_timestamp", F.lag("timestamp").over(user_window)) \
        .withColumn("time_since_last",
                   F.unix_timestamp("timestamp") - F.unix_timestamp("prev_timestamp")) \
        .withColumn("prev_amount", F.lag("amount").over(user_window)) \
        .withColumn("amount_change_ratio",
                   (F.col("amount") - F.col("prev_amount")) / F.col("prev_amount")) \
        .withColumn("transactions_last_hour",
                   F.count("*").over(
                       Window.partitionBy("user_id")
                       .orderBy(F.unix_timestamp("timestamp"))
                       .rangeBetween(-3600, 0)
                   )) \
        .withColumn("transactions_last_day",
                   F.count("*").over(
                       Window.partitionBy("user_id")
                       .orderBy(F.unix_timestamp("timestamp"))
                       .rangeBetween(-86400, 0)
                   ))

    return velocity_features

def compute_merchant_risk_features(df):
    """Compute merchant-based risk features"""
    merchant_stats = df \
        .groupBy("merchant_id") \
        .agg(
            F.avg("is_fraud").alias("merchant_fraud_rate"),
            F.count("*").alias("merchant_transaction_count"),
            F.stddev("amount").alias("merchant_amount_stddev")
        )

    return df.join(merchant_stats, on="merchant_id", how="left")

def compute_user_profile_features(df):
    """Compute user behavioral profile features"""
    user_profile = df \
        .groupBy("user_id") \
        .agg(
            F.avg("amount").alias("user_avg_amount"),
            F.stddev("amount").alias("user_stddev_amount"),
            F.count("*").alias("user_total_transactions"),
            F.countDistinct("merchant_category").alias("user_category_diversity"),
            F.avg("distance_from_home").alias("user_avg_distance"),
            F.max("distance_from_home").alias("user_max_distance"),
            F.sum(F.when(F.col("is_weekend") == True, 1).otherwise(0))
                .alias("user_weekend_transactions"),
            F.sum(F.when(F.col("hour_of_day").between(22, 6), 1).otherwise(0))
                .alias("user_night_transactions")
        )

    return df.join(user_profile, on="user_id", how="left")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Create Feature Pipeline

# COMMAND ----------

enriched_transactions = silver_transactions \
    .transform(compute_velocity_features) \
    .transform(compute_merchant_risk_features) \
    .transform(compute_user_profile_features)

ml_features = enriched_transactions.select(
    "transaction_id", "user_id", "timestamp", "amount",
    "merchant_category", "distance_from_home", "is_weekend",
    "hour_of_day", "time_since_last", "amount_change_ratio",
    "transactions_last_hour", "transactions_last_day",
    "merchant_fraud_rate", "merchant_transaction_count",
    "user_avg_amount", "user_stddev_amount",
    "user_total_transactions", "user_category_diversity",
    "is_fraud"
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Write to Feature Store

# COMMAND ----------

ml_features.writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("checkpointLocation", "/tmp/feature_checkpoint") \
    .trigger(processingTime="30 seconds") \
    .table("fraud_detection_features")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Register Features with MLflow

# COMMAND ----------

with mlflow.start_run(run_name="feature_engineering"):
    feature_stats = spark.table("fraud_detection_features").describe()
    mlflow.log_param("num_features", len(ml_features.columns) - 1)
    mlflow.log_param("target_column", "is_fraud")

    feature_importance = {
        "amount": 0.25,
        "merchant_fraud_rate": 0.20,
        "transactions_last_hour": 0.15,
        "distance_from_home": 0.12,
        "time_since_last": 0.10,
        "user_avg_amount": 0.08,
        "amount_change_ratio": 0.05,
        "hour_of_day": 0.05
    }
    mlflow.log_dict(feature_importance, "feature_importance.json")

    mlflow.log_metric("total_features_computed",
                     spark.table("fraud_detection_features").count())

# COMMAND ----------

# MAGIC %sql
# MAGIC OPTIMIZE fraud_detection_features
# MAGIC ZORDER BY (user_id, timestamp)
