BEGIN READ ONLY;
SELECT current_timestamp AS observed_at,
       table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_name ILIKE '%forecast%'
ORDER BY table_name;
ROLLBACK;
