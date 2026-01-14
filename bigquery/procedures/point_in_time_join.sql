-- Procedure to compute point-in-time correct features
CREATE OR REPLACE PROCEDURE `feature_store.compute_point_in_time_features`(
  IN entity_table STRING,
  IN timestamp_column STRING,
  IN output_table STRING
)
BEGIN
  DECLARE query STRING;

  SET query = FORMAT("""
    WITH entity_events AS (
      SELECT * FROM `%s`
    ),
    user_features_pit AS (
      SELECT
        e.user_id,
        e.%s as event_timestamp,
        uf.* EXCEPT(user_id, feature_timestamp, created_at, updated_at)
      FROM entity_events e
      LEFT JOIN `feature_store.user_features` uf
      ON e.user_id = uf.user_id
      AND uf.feature_timestamp = (
        SELECT MAX(feature_timestamp)
        FROM `feature_store.user_features` uf2
        WHERE uf2.user_id = e.user_id
        AND uf2.feature_timestamp <= e.%s
      )
    ),
    merchant_features_pit AS (
      SELECT
        e.merchant_id,
        e.%s as event_timestamp,
        mf.* EXCEPT(merchant_id, feature_timestamp, created_at, updated_at)
      FROM entity_events e
      LEFT JOIN `feature_store.merchant_features` mf
      ON e.merchant_id = mf.merchant_id
      AND mf.feature_timestamp = (
        SELECT MAX(feature_timestamp)
        FROM `feature_store.merchant_features` mf2
        WHERE mf2.merchant_id = e.merchant_id
        AND mf2.feature_timestamp <= e.%s
      )
    )
    SELECT
      e.*,
      uf.* EXCEPT(user_id, event_timestamp),
      mf.* EXCEPT(merchant_id, event_timestamp)
    FROM entity_events e
    LEFT JOIN user_features_pit uf ON e.user_id = uf.user_id AND e.%s = uf.event_timestamp
    LEFT JOIN merchant_features_pit mf ON e.merchant_id = mf.merchant_id AND e.%s = mf.event_timestamp
  """,
  entity_table, timestamp_column, timestamp_column,
  timestamp_column, timestamp_column, timestamp_column, timestamp_column
  );

  EXECUTE IMMEDIATE FORMAT("CREATE OR REPLACE TABLE `%s` AS %s", output_table, query);
END;
