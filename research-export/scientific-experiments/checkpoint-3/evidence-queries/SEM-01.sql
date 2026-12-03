BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_timestamp AS observed_at, id, title, source_platform,
       content, content_hash, is_duplicate, status
FROM dp_processed_articles
WHERE id IN (
  '4946c0ba092e503d4e3de89dad6fb795',
  'dff036760baf3610ef32d6c5b723c5b2',
  'e8b4feeb80b4d584e1226f84b5114a48'
)
ORDER BY id;
COMMIT;
