BEGIN READ ONLY;
SELECT current_timestamp AS observed_at,
       month, technology_name, job_count, article_count
FROM tech_analytics
WHERE lower(technology_name) IN ('python', 'java')
  AND month >= DATE '2026-07-01'
  AND month < DATE '2027-01-01'
ORDER BY month, technology_name;
ROLLBACK;
