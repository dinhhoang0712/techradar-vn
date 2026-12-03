MATCH (j:Job {id: '0e3493c63d11281635182ab800ee9e4b'})
      -[python_edge:REQUIRES]->(python:Technology)
WHERE toLower(python.name) = 'python'
MATCH (j)-[other_edge:REQUIRES]->(other:Technology)
WHERE toLower(other.name) <> 'python'
OPTIONAL MATCH (j)-[posted:POSTED_BY]->(c:Company)
RETURN j.id AS job_id, j.name AS job_title,
       type(python_edge) AS python_relationship, python.name AS python,
       type(other_edge) AS other_relationship, other.name AS other_technology,
       type(posted) AS company_relationship,
       c.id AS company_id, c.name AS company_name, c.location AS company_location
ORDER BY other_technology
