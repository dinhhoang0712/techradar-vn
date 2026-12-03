BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_timestamp AS observed_at, id AS analytics_row_id, month, technology_name,
       job_count, article_count, growth_rate, mom_growth, yoy_growth
FROM tech_analytics
WHERE lower(technology_name) = 'python'
  AND month IN (DATE '2026-07-01', DATE '2026-12-01')
ORDER BY month;
COMMIT;
