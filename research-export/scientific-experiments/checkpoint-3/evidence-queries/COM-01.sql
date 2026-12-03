BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_timestamp AS observed_at, id AS job_id, job_title,
       company_name, company_location, technologies
FROM dp_processed_jobs
WHERE id IN (
  '0e3493c63d11281635182ab800ee9e4b',
  'ecfba890e3b4e06533b6f6fc32051b78',
  'e5a98d148b906db41787036c73ecc043'
)
ORDER BY id;
COMMIT;
