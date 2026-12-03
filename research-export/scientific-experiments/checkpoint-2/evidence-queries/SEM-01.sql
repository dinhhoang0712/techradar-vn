BEGIN READ ONLY;
SELECT current_timestamp AS observed_at,
       id, title, entity_techs, source_platform
FROM dp_processed_articles
WHERE status = 'processed'
  AND entity_techs && ARRAY['Python']::text[]
ORDER BY id
LIMIT 20;
ROLLBACK;
