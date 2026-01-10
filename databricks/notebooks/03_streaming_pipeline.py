# Databricks notebook source
# MAGIC %md
# MAGIC # Streaming Pipeline for Transaction Processing

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, BooleanType, IntegerType, TimestampType

# COMMAND ----------

transaction_schema = StructType([
    StructField("transaction_id", StringType(), False),
    StructField("user_id", StringType(), False),
    StructField("merchant_id", StringType(), False),
    StructField("amount", DoubleType(), False),
    StructField("merchant_category", StringType(), True),
    StructField("timestamp", TimestampType(), False),
    StructField("location", StringType(), True),
    StructField("user_location", StringType(), True),
    StructField("distance_from_home", DoubleType(), True),
    StructField("days_since_last_transaction", IntegerType(), True),
    StructField("is_weekend", BooleanType(), True),
    StructField("hour_of_day", IntegerType(), True),
    StructField("device_id", StringType(), True),
    StructField("is_fraud", BooleanType(), True),
])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read from Kafka Stream

# COMMAND ----------

kafka_stream = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "fraud-detection.transactions")
    .option("startingOffsets", "latest")
    .load()
)

parsed_stream = (
    kafka_stream
    .select(F.from_json(F.col("value").cast("string"), transaction_schema).alias("data"))
    .select("data.*")
    .withColumn("ingestion_timestamp", F.current_timestamp())
    .withColumn("transaction_date", F.to_date("timestamp"))
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write to Bronze Delta Table

# COMMAND ----------

bronze_query = (
    parsed_stream.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", "/tmp/bronze_checkpoint")
    .trigger(processingTime="10 seconds")
    .table("fraud_detection.bronze_transactions")
)

# COMMAND ----------

print("Streaming pipeline started successfully!")
