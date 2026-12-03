MATCH (j:Job)-[p:POSTED_BY]->(c:Company)
WHERE j.id IN [
  '0e3493c63d11281635182ab800ee9e4b',
  'ecfba890e3b4e06533b6f6fc32051b78',
  'e5a98d148b906db41787036c73ecc043'
]
RETURN j.id AS job_id, j.name AS job_title, type(p) AS posted_relationship,
       properties(p) AS relationship_properties,
       c.id AS company_id, c.name AS company_name, c.location AS company_location
ORDER BY job_id
