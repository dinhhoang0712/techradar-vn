BEGIN READ ONLY;
SELECT current_timestamp AS observed_at,
       id, job_title, technologies
FROM dp_processed_jobs
WHERE status = 'processed'
  AND technologies @> ARRAY['Python']::text[]
ORDER BY id
LIMIT 20;
ROLLBACK;
