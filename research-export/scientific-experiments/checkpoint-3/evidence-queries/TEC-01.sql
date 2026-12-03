BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_timestamp AS observed_at, id, job_title, company_name,
       company_location, technologies, skills, requirement
FROM dp_processed_jobs
WHERE id = '177c7d82d746926a226d725e78efef5a'
  AND status = 'processed';
COMMIT;
