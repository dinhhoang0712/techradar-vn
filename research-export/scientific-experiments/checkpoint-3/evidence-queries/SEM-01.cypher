MATCH (a:Article)
WHERE a.id IN [
  '4946c0ba092e503d4e3de89dad6fb795',
  'dff036760baf3610ef32d6c5b723c5b2',
  'e8b4feeb80b4d584e1226f84b5114a48'
]
RETURN a.id AS article_id, a.title AS title, a.content AS content,
       a.source_platform AS source_platform
ORDER BY article_id
