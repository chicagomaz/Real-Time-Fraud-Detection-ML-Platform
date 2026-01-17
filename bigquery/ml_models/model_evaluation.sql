-- Model Evaluation Queries

-- Evaluate model performance
SELECT *
FROM ML.EVALUATE(MODEL `feature_store.fraud_detection_bqml`,
  (SELECT * FROM `feature_store.training_data_v1`
   WHERE event_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY))
);

-- Get feature importance
SELECT *
FROM ML.GLOBAL_EXPLAIN(MODEL `feature_store.fraud_detection_bqml`)
ORDER BY attribution DESC;

-- Confusion matrix
SELECT *
FROM ML.CONFUSION_MATRIX(MODEL `feature_store.fraud_detection_bqml`,
  (SELECT * FROM `feature_store.training_data_v1`
   WHERE event_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY))
);

-- ROC curve
SELECT *
FROM ML.ROC_CURVE(MODEL `feature_store.fraud_detection_bqml`,
  (SELECT * FROM `feature_store.training_data_v1`
   WHERE event_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY))
);
