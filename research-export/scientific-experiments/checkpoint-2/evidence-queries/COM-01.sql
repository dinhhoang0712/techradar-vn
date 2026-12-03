BEGIN READ ONLY;
SELECT current_timestamp AS observed_at,
       count(*) AS matching_job_rows,
       count(DISTINCT company_name) AS distinct_company_name_strings
FROM dp_processed_jobs
WHERE status = 'processed'
  AND lower(company_location) LIKE '%hà nội%';
ROLLBACK;
