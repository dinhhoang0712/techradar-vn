BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_timestamp AS observed_at, table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('dp_processed_jobs', 'tech_analytics')
ORDER BY table_name, ordinal_position;

SELECT current_timestamp AS observed_at,
       min(month) AS earliest_analytics_month,
       max(month) AS latest_analytics_month,
       count(DISTINCT month) AS observed_months
FROM tech_analytics;
COMMIT;
