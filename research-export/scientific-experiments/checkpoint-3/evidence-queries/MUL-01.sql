BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_timestamp AS observed_at, id AS job_id, job_title,
       company_name, company_location, technologies, skills, requirement
FROM dp_processed_jobs
WHERE id = '0e3493c63d11281635182ab800ee9e4b'
  AND status = 'processed';
COMMIT;
