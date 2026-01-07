-- Unity Catalog Setup for Fraud Detection Platform

CREATE CATALOG IF NOT EXISTS fraud_detection_catalog;
USE CATALOG fraud_detection_catalog;

CREATE SCHEMA IF NOT EXISTS bronze COMMENT 'Raw ingested data';
CREATE SCHEMA IF NOT EXISTS silver COMMENT 'Cleaned and enriched data';
CREATE SCHEMA IF NOT EXISTS gold COMMENT 'Aggregated features and ML-ready datasets';
CREATE SCHEMA IF NOT EXISTS ml_models COMMENT 'Registered ML models and metadata';

GRANT USAGE ON CATALOG fraud_detection_catalog TO `data-engineers`;
GRANT USAGE ON SCHEMA bronze TO `data-engineers`;
GRANT USAGE ON SCHEMA silver TO `data-engineers`;
GRANT USAGE ON SCHEMA gold TO `data-engineers`;
GRANT SELECT ON SCHEMA gold TO `data-scientists`;
GRANT USAGE ON SCHEMA ml_models TO `data-scientists`;
