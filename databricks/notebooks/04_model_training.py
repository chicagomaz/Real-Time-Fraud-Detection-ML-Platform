# Databricks notebook source
# MAGIC %md
# MAGIC # Model Training for Fraud Detection

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.classification import GBTClassifier, RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml import Pipeline
import mlflow
import mlflow.spark

# COMMAND ----------

training_data = spark.table("fraud_detection_features") \
    .filter(F.col("timestamp").isNotNull()) \
    .na.fill(0)

train_data, test_data = training_data.randomSplit([0.8, 0.2], seed=42)

print(f"Training samples: {train_data.count()}")
print(f"Test samples: {test_data.count()}")
print(f"Fraud rate: {training_data.filter(F.col('is_fraud') == True).count() / training_data.count():.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Build ML Pipeline

# COMMAND ----------

feature_columns = [
    "amount", "distance_from_home", "hour_of_day",
    "time_since_last", "amount_change_ratio",
    "transactions_last_hour", "transactions_last_day",
    "merchant_fraud_rate", "merchant_transaction_count",
    "user_avg_amount", "user_stddev_amount",
    "user_total_transactions", "user_category_diversity"
]

assembler = VectorAssembler(
    inputCols=feature_columns,
    outputCol="features_raw",
    handleInvalid="skip"
)

scaler = StandardScaler(
    inputCol="features_raw",
    outputCol="features",
    withStd=True,
    withMean=True
)

gbt = GBTClassifier(
    labelCol="is_fraud",
    featuresCol="features",
    maxDepth=6,
    maxIter=100,
    seed=42
)

pipeline = Pipeline(stages=[assembler, scaler, gbt])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Train and Evaluate

# COMMAND ----------

with mlflow.start_run(run_name="fraud_detection_gbt"):
    model = pipeline.fit(train_data)
    predictions = model.transform(test_data)

    evaluator = BinaryClassificationEvaluator(
        labelCol="is_fraud",
        rawPredictionCol="rawPrediction",
        metricName="areaUnderROC"
    )

    auc = evaluator.evaluate(predictions)

    mlflow.log_metric("auc_roc", auc)
    mlflow.log_param("max_depth", 6)
    mlflow.log_param("max_iter", 100)
    mlflow.log_param("num_features", len(feature_columns))

    mlflow.spark.log_model(model, "fraud_detection_model")

    print(f"AUC-ROC: {auc:.4f}")

# COMMAND ----------

print("Model training complete!")
