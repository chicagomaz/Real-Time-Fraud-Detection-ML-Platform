-- Backfill procedure for historical features
CREATE OR REPLACE PROCEDURE `feature_store.backfill_features`(
  IN start_date DATE,
  IN end_date DATE,
  IN batch_size_days INT64
)
BEGIN
  DECLARE current_date_val DATE DEFAULT start_date;

  WHILE current_date_val < end_date DO
    CALL `feature_store.compute_aggregated_features`(
      30,
      TIMESTAMP(current_date_val)
    );

    SET current_date_val = DATE_ADD(current_date_val, INTERVAL batch_size_days DAY);
  END WHILE;
END;
